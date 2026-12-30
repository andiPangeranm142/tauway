"""Full localnet registration receipt: subnet, neurons, weights, read back.

Runs against a local subtensor (official Docker image) using the public
dev account Alice (//Alice, funded only in localnet genesis) plus three
throwaway wallets created in a temp directory. No real funds, no real
wallet. Tauway proves the signed scaffold round trip and the read-only
chain probe; the bittensor SDK executes the chain lifecycle. The JSON
receipt carries addresses and chain facts only, never key material.
"""
import argparse
import asyncio
import datetime
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tauway import chaincheck, dryrun  # noqa: E402

ALICE_SS58 = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"


def log(step, **facts):
    print(json.dumps({"step": step, **facts}), flush=True)


def result_facts(result):
    facts = {"success": bool(result.success),
             "extrinsic_id": getattr(result, "extrinsic_id", None)}
    data = getattr(result, "data", None) or {}
    for key in ("netuid", "registration_mode", "uid"):
        if key in data:
            facts[key] = data[key]
    if not result.success:
        err = getattr(result, "error", None)
        facts["error"] = str(getattr(err, "name", None) or result.message)
        facts["remediation"] = getattr(err, "remediation", None)
    return facts


async def execute(client, intent, signer, step):
    result = await client.execute(intent, signer)
    facts = result_facts(result)
    log(step, **facts)
    if not result.success:
        raise RuntimeError(f"{step} failed: {facts}")
    return result, facts


async def wait_block(client, target, timeout=600):
    deadline = time.time() + timeout
    while time.time() < deadline:
        block = await client.block()
        if block >= target:
            return block
        await asyncio.sleep(2)
    raise RuntimeError(f"block {target} not reached in {timeout}s")


async def main_async(out_path):
    import bittensor as bt
    from bittensor.keyfiles import Keypair
    from bittensor.wallet import Wallet

    receipt = {
        "observed_at": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        "network": "local",
        "endpoint": "ws://127.0.0.1:9944",
        "image": dryrun.LOCALNET_IMAGE,
        "dev_account": ALICE_SS58,
        "steps": {},
    }

    probe = None
    for attempt in range(15):
        try:
            probe = chaincheck.check("local", timeout=30)
            break
        except Exception as exc:
            log("tauway_chaincheck_retry", attempt=attempt, error=str(exc))
            time.sleep(3)
    if probe is None:
        raise RuntimeError("tauway chaincheck never answered")
    receipt["tauway_chaincheck"] = probe
    log("tauway_chaincheck", block=probe["block_number"])

    trip = dryrun.scaffold_roundtrip()
    uids, weights_u16 = dryrun.to_u16(trip.get("weights_dry_run", {}))
    receipt["tauway_roundtrip"] = {
        "answer": trip.get("answer"),
        "answer_signature_verified": trip.get("answer_signature_verified"),
        "weights_dry_run": trip.get("weights_dry_run"),
        "weight_intent_u16": {"uids": uids, "weights_u16": weights_u16},
    }
    log("tauway_roundtrip", answer=trip.get("answer"),
        verified=trip.get("answer_signature_verified"))

    alice = Keypair.create_from_uri("//Alice")
    assert alice.ss58_address == ALICE_SS58, alice.ss58_address

    with tempfile.TemporaryDirectory() as tmp:
        wallets = {}
        for role in ("owner", "validator", "miner"):
            wallet = Wallet(name=role, hotkey="default", path=tmp)
            wallet.create_new_coldkey(use_password=False, suppress=True)
            wallet.create_new_hotkey(use_password=False, suppress=True)
            wallets[role] = wallet
            receipt.setdefault("addresses", {})[role] = {
                "coldkey": wallet.coldkey.ss58_address,
                "hotkey": wallet.hotkey.ss58_address,
            }
        log("wallets_created", roles=list(wallets))

        async with bt.Subtensor("local") as client:
            receipt["block_start"] = await client.block()
            balance = await client.balances.get(ALICE_SS58)
            receipt["alice_balance_tao"] = str(balance)
            log("alice_balance", balance=str(balance),
                block=receipt["block_start"])

            for role, amount in (("owner", 10000), ("validator", 1000),
                                 ("miner", 100)):
                _, facts = await execute(
                    client,
                    bt.Transfer(
                        dest_ss58=wallets[role].coldkey.ss58_address,
                        amount_tao=amount),
                    alice, f"fund_{role}")
                receipt["steps"][f"fund_{role}"] = facts

            result, facts = await execute(
                client, bt.RegisterSubnet(), wallets["owner"],
                "register_subnet")
            receipt["steps"]["register_subnet"] = facts
            netuid = facts.get("netuid")
            if netuid is None:
                netuid = max(
                    info.netuid for info in await client.subnets.all())
            netuid = int(netuid)
            receipt["netuid"] = netuid
            log("netuid", netuid=netuid)

            schedule = await client.subnets.subnet_start_schedule(netuid)
            receipt["start_schedule"] = schedule
            log("start_schedule", **schedule)
            await wait_block(client, int(schedule["earliest_start_block"]))

            _, facts = await execute(
                client, bt.StartCall(netuid=netuid), wallets["owner"],
                "start_call")
            receipt["steps"]["start_call"] = facts

            for role in ("validator", "miner"):
                _, facts = await execute(
                    client, bt.BurnedRegister(netuid=netuid),
                    wallets[role], f"burned_register_{role}")
                receipt["steps"][f"burned_register_{role}"] = facts

            graph = await client.subnets.metagraph(netuid)
            uid_by_hotkey = {n.hotkey: n.uid for n in graph.neurons}
            validator_uid = uid_by_hotkey[
                wallets["validator"].hotkey.ss58_address]
            miner_uid = uid_by_hotkey[wallets["miner"].hotkey.ss58_address]
            receipt["uids"] = {"validator": validator_uid,
                               "miner": miner_uid}
            log("uids", validator=validator_uid, miner=miner_uid,
                neurons=len(graph.neurons), block=graph.block)

            _, facts = await execute(
                client,
                bt.AddStake(
                    hotkey_ss58=wallets["validator"].hotkey.ss58_address,
                    netuid=netuid, amount_tao=500,
                    slippage_protection=False),
                wallets["validator"], "stake_validator")
            receipt["steps"]["stake_validator"] = facts

            for name, value in (("commit_reveal_weights_enabled", 0),):
                facts = None
                for attempt in range(36):
                    result = await client.execute(
                        bt.SetHyperparameter(netuid=netuid, name=name,
                                             value=value),
                        wallets["owner"])
                    facts = result_facts(result)
                    log(f"set_{name}_attempt", attempt=attempt, **facts)
                    if result.success:
                        break
                    await asyncio.sleep(10)
                receipt["steps"][f"set_{name}"] = facts

            last_error = None
            for attempt in range(60):
                try:
                    result = await client.execute(
                        bt.SetWeights(netuid=netuid,
                                      weights={miner_uid: 1.0}),
                        wallets["validator"])
                except Exception as exc:
                    facts = {"success": False, "error": str(exc)}
                    log("set_weights_attempt", attempt=attempt, **facts)
                    last_error = facts
                    await asyncio.sleep(10)
                    continue
                facts = result_facts(result)
                log("set_weights_attempt", attempt=attempt, **facts)
                if result.success:
                    receipt["steps"]["set_weights"] = facts
                    receipt["steps"]["set_weights"]["attempts"] = attempt + 1
                    break
                last_error = facts
                await asyncio.sleep(10)
            else:
                raise RuntimeError(f"set_weights never succeeded: "
                                   f"{last_error}")

            graph = await client.subnets.metagraph(netuid)
            rows = {}
            for attempt in range(36):
                rows = await client.weights.weights(netuid)
                if rows.get(validator_uid, {}).get(miner_uid, 0.0) > 0:
                    break
                log("weights_read_back_wait", attempt=attempt, rows=rows)
                await asyncio.sleep(10)
            graph = await client.subnets.metagraph(netuid)
            receipt["block_end"] = await client.block()
            receipt["metagraph"] = {
                "block": graph.block,
                "neurons": [
                    {"uid": n.uid, "hotkey": n.hotkey,
                     "coldkey": n.coldkey,
                     "validator_permit": bool(n.validator_permit),
                     "total_stake": str(n.total_stake),
                     "block_at_registration": n.block_at_registration}
                    for n in graph.neurons
                ],
            }
            receipt["weights_read_back"] = {
                str(uid): {str(t): w for t, w in row.items()}
                for uid, row in rows.items()
            }
            miner_weight = rows.get(validator_uid, {}).get(miner_uid, 0.0)
            receipt["miner_weight_read_back"] = miner_weight
            log("read_back", block=receipt["block_end"],
                miner_weight=miner_weight,
                permit=[n.validator_permit for n in graph.neurons])
            if miner_weight <= 0:
                raise RuntimeError(
                    f"weights read back empty for validator "
                    f"{validator_uid}: {rows}")

    receipt["verdict"] = "LOCALNET REGISTRATION PROVEN"
    Path(out_path).write_text(json.dumps(receipt, indent=2) + "\n",
                              encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="localnet-receipt.json")
    args = parser.parse_args()
    return asyncio.run(main_async(args.out))


if __name__ == "__main__":
    raise SystemExit(main())
