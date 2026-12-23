#!/usr/bin/env python3
"""Offline postfiatd AccountDelete lifecycle model.

Pinned postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55.
Tx ttACCOUNT_DELETE 21, Delegation::notDelegatable, uint256{}
feature field, mustDeleteAcct, sfDestination required,
sfDestinationTag/sfCredentialIDs optional
(include/xrpl/protocol/detail/transactions.macro:319-327).
Transactor src/xrpld/app/tx/detail/DeleteAccount.cpp (445
lines): checkExtraFeatures :42-52, preflight :55-66,
calculateBaseFee :69-73, nonObligationDeleter :201-226,
preclaim :231-363, doApply :366-443. DeleteAccount.h:27-52
(Blocker consequences :30). Generic preflight
Transactor.h:410-435; flag mask Transactor.cpp:87-93,303-306;
preclaim order applySteps.cpp:171-234; owner-reserve fee
Transactor.cpp:350-367; checkFee :380-441; payFee/mSourceBalance
:445-477,688; checkSign :708-787; checkSingleSign :833-891;
checkMultiSign :894-...; checkPermission default :315-327.
Credentials: checkFields src/libxrpl/ledger/
CredentialHelpers.cpp:125-149, valid :155-193, removeExpired
:42-64, authorizedDepositPreauth :236-261, verifyDepositPreauth
:361-394. Cleanup src/libxrpl/ledger/View.cpp:3414-3493.
Cap maxDeletableDirEntries=1000, maxCredentialsArraySize=8
(include/xrpl/protocol/Protocol.h:69,247). Synthetic model:
does not execute postfiatd code.
"""
import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TF_UNIVERSAL = 0x80000000 | 0x40000000
LSF = {"password_spent": 0x00010000, "require_dest_tag": 0x00020000,
       "disable_master": 0x00100000, "deposit_auth": 0x01000000,
       "accepted": 0x00010000}
CODES = {"telINSUF_FEE_P": -394, "temMALFORMED": -299,
         "temBAD_FEE": -295, "temDST_IS_SRC": -279,
         "temINVALID": -277, "temINVALID_FLAG": -276,
         "temDISABLED": -273, "tefBAD_AUTH": -196,
         "tefBAD_LEDGER": -195, "tefINTERNAL": -192,
         "tefMASTER_DISABLED": -188, "tefBAD_SIGNATURE": -186,
         "tefNOT_MULTI_SIGNING": -184, "tefBAD_AUTH_MASTER": -183,
         "tefTOO_BIG": -181, "terINSUF_FEE_B": -97,
         "terNO_ACCOUNT": -96, "tesSUCCESS": 0, "tecNO_DST": 124,
         "tecINSUFF_FEE": 136, "tecNO_PERMISSION": 139,
         "tecDST_TAG_NEEDED": 143, "tecEXPIRED": 148,
         "tecHAS_OBLIGATIONS": 151, "tecTOO_SOON": 152,
         "tecINCOMPLETE": 169, "tecBAD_CREDENTIALS": 193,
         "tecNO_DELEGATE_PERMISSION": 198}
# Ledger entry types, ledger_entries.macro line in comment.
DELETABLE = {"NFTokenOffer": 0x0037,   # :45
             "DID": 0x0049,            # :80
             "SignerList": 0x0053,     # :122
             "Ticket": 0x0054,         # :136
             "Offer": 0x006F,          # :245
             "DepositPreauth": 0x0070,  # :264
             "Oracle": 0x0080,         # :439
             "Credential": 0x0081,     # :455
             "Delegate": 0x0083}       # :482
BLOCKING = {"Check": 0x0043, "NFTokenPage": 0x0050,
            "AccountRoot": 0x0061, "RippleState": 0x0072,
            "Escrow": 0x0075, "PayChannel": 0x0078,
            "AMM": 0x0079, "MPTokenIssuance": 0x007E,
            "MPToken": 0x007F, "PermissionedDomain": 0x0082,
            "Vault": 0x0084}
CONSTANTS = {"pin": PIN, "tx_type": 21, "entry_type": 0x0061,
             "tf_universal": TF_UNIVERSAL, "lsf": LSF,
             "codes": CODES, "deletable": DELETABLE,
             "blocking": BLOCKING, "seq_delta": 255,
             "max_deletable_dir_entries": 1000,
             "max_credentials": 8}
EXPECTED_CONSTANTS_SHA256 = "24e937a8cd312b592bb82e3e89da75c6115fbf52d937afafc7eec90711d08f06"

RULES = {"deletable_accounts": True, "credentials": True,
         "deposit_auth": True, "nft_v1": True,
         "fix_nft_remint": True}
CASES = []


def case(name, expected, actual):
    CASES.append({"case": name, "expected": expected,
                  "actual": actual, "pass": expected == actual})


def check_extra_features(rules, creds_present):
    # DeleteAccount.cpp:42-52; false -> temDISABLED generic.
    if not rules["deletable_accounts"]:
        return "temDISABLED"
    if creds_present and not rules["credentials"]:
        return "temDISABLED"
    return "tesSUCCESS"


def cred_fields(creds):
    # CredentialHelpers.cpp:125-149.
    if creds is None:
        return "tesSUCCESS"
    if not creds or len(creds) > 8 or len(set(creds)) != len(creds):
        return "temMALFORMED"
    return "tesSUCCESS"


def preflight(src, dst, creds=None, flags=0):
    # Generic flag mask first (Transactor.cpp:87-93), then
    # DeleteAccount.cpp:55-66 branch order.
    if flags & ~TF_UNIVERSAL & 0xFFFFFFFF:
        return "temINVALID_FLAG"
    if src == dst:
        return "temDST_IS_SRC"
    return cred_fields(creds)


def base_fee(increment, base, signers=0):
    # DeleteAccount.cpp:69-73 -> Transactor.cpp:350-367:
    # one owner-reserve increment; signer count unread.
    return increment


def check_fee(fee, fee_due, balance, open_ledger, native=True):
    # Transactor.cpp:380-441 (batch branch omitted: not
    # delegatable/batch shape not modelled).
    if not native or fee < 0:
        return "temBAD_FEE"
    if open_ledger and fee < fee_due:
        return "telINSUF_FEE_P"
    if fee == 0:
        return "tesSUCCESS"
    if balance is None:
        return "terNO_ACCOUNT"
    if balance < fee:
        if balance > 0 and not open_ledger:
            return "tecINSUFF_FEE"
        return "terINSUF_FEE_B"
    return "tesSUCCESS"


def cred_valid(creds, store, src):
    # CredentialHelpers.cpp:155-193; expiry deferred.
    if creds is None:
        return "tesSUCCESS"
    for c in creds:
        e = store.get(c)
        if e is None or e["subject"] != src or not e["accepted"]:
            return "tecBAD_CREDENTIALS"
    return "tesSUCCESS"


def preclaim(dst_exists=True, dst_flags=0, dst_tag=None,
             creds=None, cred_store=None, src="SRC",
             preauthed=False, src_exists=True, minted=0,
             burned=0, nft_page=False, sequence=0,
             first_nft_seq=None, ledger_seq=100000,
             entries=(), rules=None):
    # DeleteAccount.cpp:231-363 exact branch order.
    rules = rules or RULES
    if not dst_exists:
        return "tecNO_DST"
    if dst_flags & LSF["require_dest_tag"] and dst_tag is None:
        return "tecDST_TAG_NEEDED"
    err = cred_valid(creds, cred_store or {}, src)
    if err != "tesSUCCESS":
        return err
    if creds is None:
        if (rules["deposit_auth"]
                and dst_flags & LSF["deposit_auth"]
                and not preauthed):
            return "tecNO_PERMISSION"
    if not src_exists:
        return "terNO_ACCOUNT"
    if rules["nft_v1"]:
        if minted != burned:
            return "tecHAS_OBLIGATIONS"
        if nft_page:
            return "tecHAS_OBLIGATIONS"
    if sequence + 255 > ledger_seq:
        return "tecTOO_SOON"
    if rules["fix_nft_remint"] and (
            (first_nft_seq or 0) + minted + 255 > ledger_seq):
        return "tecTOO_SOON"
    count = 0
    for e in entries:
        if e is None:
            return "tefBAD_LEDGER"
        if e not in DELETABLE:
            return "tecHAS_OBLIGATIONS"
        count += 1
        if count > 1000:
            return "tefTOO_BIG"
    return "tesSUCCESS"


def do_apply(src_balance, fee, dst_balance, dst_flags=0,
             creds=None, cred_expired=False, rules=None,
             account_preauthed=False, cred_preauthed=False,
             cleanup_result="tesSUCCESS", dir_delete_ok=True,
             src_exists=True, dst_exists=True):
    # DeleteAccount.cpp:366-443. mSourceBalance is balance
    # after fee (Transactor.cpp:470,688).
    rules = rules or RULES
    if not src_exists or not dst_exists:
        return ("tefBAD_LEDGER", dst_balance, src_balance, dst_flags)
    if rules["deposit_auth"] and creds is not None:
        # verifyDepositPreauth CredentialHelpers.cpp:361-394:
        # expired first, then account preauth, then credential.
        if cred_expired:
            return ("tecEXPIRED", dst_balance, src_balance, dst_flags)
        if dst_flags & LSF["deposit_auth"] and not account_preauthed:
            if not cred_preauthed:
                return ("tecNO_PERMISSION", dst_balance,
                        src_balance, dst_flags)
    if cleanup_result != "tesSUCCESS":
        return (cleanup_result, dst_balance, src_balance, dst_flags)
    remaining = src_balance - fee
    new_dst = dst_balance + remaining
    new_src = src_balance - fee - remaining
    if not dir_delete_ok:
        return ("tecHAS_OBLIGATIONS", new_dst, new_src, dst_flags)
    flags = dst_flags
    if remaining > 0 and flags & LSF["password_spent"]:
        flags &= ~LSF["password_spent"]
    return ("tesSUCCESS", new_dst, new_src, flags)


def single_sign(signer, account, regular=None, master_disabled=False):
    # Transactor.cpp:833-891 (non-fixMasterKeyAsRegularKey path
    # plus regular-key equality common to both).
    if signer == account:
        return "tefMASTER_DISABLED" if master_disabled else "tesSUCCESS"
    if regular is not None and signer == regular:
        return "tesSUCCESS"
    if regular is not None:
        return "tefBAD_AUTH"
    return "tefBAD_AUTH_MASTER"


def main():
    case("constants_and_types",
         [21, 0x0061, 255, 1000, 8, 9],
         [CONSTANTS["tx_type"], CONSTANTS["entry_type"],
          CONSTANTS["seq_delta"],
          CONSTANTS["max_deletable_dir_entries"],
          CONSTANTS["max_credentials"], len(DELETABLE)])
    case("flags_universal_mask_only",
         ["tesSUCCESS", "temINVALID_FLAG", "tesSUCCESS"],
         [preflight("A", "B", flags=0x80000000),
          preflight("A", "B", flags=0x00010000),
          preflight("A", "B", flags=TF_UNIVERSAL)])
    case("check_extra_features_deletable_off",
         ["temDISABLED", "tesSUCCESS"],
         [check_extra_features(dict(RULES, deletable_accounts=False),
                               False),
          check_extra_features(RULES, False)])
    case("check_extra_features_credentials_gate",
         ["temDISABLED", "tesSUCCESS", "temDISABLED"],
         [check_extra_features(dict(RULES, credentials=False), True),
          check_extra_features(dict(RULES, credentials=False), False),
          check_extra_features(
              dict(RULES, deletable_accounts=False, credentials=False),
              True)])
    case("preflight_self_destination",
         ["temDST_IS_SRC", "tesSUCCESS"],
         [preflight("A", "A"), preflight("A", "B")])
    case("preflight_credential_fields",
         ["temMALFORMED", "temMALFORMED", "tesSUCCESS"],
         [preflight("A", "B", creds=[]),
          preflight("A", "B", creds=["x", "x"]),
          preflight("A", "B", creds=["x"])])
    case("preflight_credential_bounds",
         ["tesSUCCESS", "temMALFORMED"],
         [cred_fields([str(i) for i in range(8)]),
          cred_fields([str(i) for i in range(9)])])
    case("preflight_branch_order",
         ["temINVALID_FLAG", "temDST_IS_SRC"],
         [preflight("A", "A", creds=[], flags=1),
          preflight("A", "A", creds=[])])
    case("base_fee_one_owner_reserve",
         [2000000, 2000000],
         [base_fee(2000000, 10), base_fee(2000000, 10, signers=3)])
    case("check_fee_open_insufficient",
         ["telINSUF_FEE_P", "tesSUCCESS"],
         [check_fee(1999999, 2000000, 5000000, True),
          check_fee(2000000, 2000000, 5000000, True)])
    case("check_fee_balance_below_fee",
         ["tecINSUFF_FEE", "terINSUF_FEE_B", "terINSUF_FEE_B"],
         [check_fee(2000000, 2000000, 100, False),
          check_fee(2000000, 2000000, 100, True),
          check_fee(2000000, 2000000, 0, False)])
    case("check_fee_bad_and_zero",
         ["temBAD_FEE", "temBAD_FEE", "tesSUCCESS", "terNO_ACCOUNT"],
         [check_fee(-1, 0, 100, True),
          check_fee(10, 0, 100, True, native=False),
          check_fee(0, 0, None, False),
          check_fee(10, 0, None, False)])
    case("preclaim_nonexistent_dst_no_creation",
         ["tecNO_DST", "tecNO_DST"],
         [preclaim(dst_exists=False),
          preclaim(dst_exists=False, dst_tag=1)])
    case("preclaim_dest_tag_needed",
         ["tecDST_TAG_NEEDED", "tesSUCCESS", "tesSUCCESS"],
         [preclaim(dst_flags=LSF["require_dest_tag"]),
          preclaim(dst_flags=LSF["require_dest_tag"], dst_tag=0),
          preclaim(dst_tag=None)])
    store = {"c1": {"subject": "SRC", "accepted": True},
             "c2": {"subject": "OTHER", "accepted": True},
             "c3": {"subject": "SRC", "accepted": False}}
    case("preclaim_credentials_valid",
         ["tecBAD_CREDENTIALS"] * 3 + ["tesSUCCESS"],
         [preclaim(creds=["missing"], cred_store=store),
          preclaim(creds=["c2"], cred_store=store),
          preclaim(creds=["c3"], cred_store=store),
          preclaim(creds=["c1"], cred_store=store)])
    case("preclaim_deposit_auth_no_credentials",
         ["tecNO_PERMISSION", "tesSUCCESS"],
         [preclaim(dst_flags=LSF["deposit_auth"]),
          preclaim(dst_flags=LSF["deposit_auth"], preauthed=True)])
    case("preclaim_deposit_auth_feature_off",
         ["tesSUCCESS"],
         [preclaim(dst_flags=LSF["deposit_auth"],
                   rules=dict(RULES, deposit_auth=False))])
    case("preclaim_credentials_postpone_deposit_auth",
         ["tesSUCCESS"],
         [preclaim(dst_flags=LSF["deposit_auth"], creds=["c1"],
                   cred_store=store, preauthed=False)])
    case("preclaim_branch_order_dst_first",
         ["tecNO_DST", "tecDST_TAG_NEEDED", "tecBAD_CREDENTIALS",
          "tecNO_PERMISSION", "terNO_ACCOUNT"],
         [preclaim(dst_exists=False, src_exists=False),
          preclaim(dst_flags=LSF["require_dest_tag"],
                   creds=["missing"], cred_store=store),
          preclaim(creds=["missing"], cred_store=store,
                   src_exists=False),
          preclaim(dst_flags=LSF["deposit_auth"], src_exists=False),
          preclaim(src_exists=False, minted=1)])
    case("nft_minted_burned_obligation",
         ["tecHAS_OBLIGATIONS", "tesSUCCESS"],
         [preclaim(minted=2, burned=1),
          preclaim(minted=2, burned=2,
                   rules=dict(RULES, fix_nft_remint=False))])
    case("nft_page_obligation",
         ["tecHAS_OBLIGATIONS", "tesSUCCESS"],
         [preclaim(nft_page=True),
          preclaim(nft_page=False)])
    case("nft_gate_off_skips_obligations",
         ["tesSUCCESS"],
         [preclaim(minted=5, burned=0, nft_page=True,
                   rules=dict(RULES, nft_v1=False,
                              fix_nft_remint=False))])
    case("sequence_too_soon_boundary",
         ["tecTOO_SOON", "tesSUCCESS", "tecTOO_SOON"],
         [preclaim(sequence=746, ledger_seq=1000,
                   rules=dict(RULES, fix_nft_remint=False)),
          preclaim(sequence=745, ledger_seq=1000,
                   rules=dict(RULES, fix_nft_remint=False)),
          preclaim(sequence=1000, ledger_seq=1000,
                   rules=dict(RULES, fix_nft_remint=False))])
    case("fix_remint_too_soon",
         ["tecTOO_SOON", "tesSUCCESS", "tesSUCCESS"],
         [preclaim(sequence=0, first_nft_seq=700, minted=46,
                   burned=46, ledger_seq=1000),
          preclaim(sequence=0, first_nft_seq=700, minted=45,
                   burned=45, ledger_seq=1000),
          preclaim(sequence=0, first_nft_seq=700, minted=46,
                   burned=46, ledger_seq=1000,
                   rules=dict(RULES, fix_nft_remint=False))])
    case("fix_remint_absent_fields_default_zero",
         ["tesSUCCESS", "tesSUCCESS"],
         [preclaim(sequence=0, ledger_seq=1000),
          preclaim(sequence=0, ledger_seq=255)])
    case("obligations_deletable_types_and_empty_dir",
         ["tesSUCCESS", "tesSUCCESS"],
         [preclaim(entries=list(DELETABLE)),
          preclaim(entries=())])
    case("obligations_blocking_types",
         ["tecHAS_OBLIGATIONS"] * len(BLOCKING),
         [preclaim(entries=[t]) for t in BLOCKING])
    case("obligations_mixed_traversal_order",
         ["tecHAS_OBLIGATIONS", "tesSUCCESS"],
         [preclaim(entries=["Offer", "Ticket", "Escrow"]),
          preclaim(entries=["Offer", "Ticket", "SignerList"])])
    case("deletable_cap_1000_passes",
         ["tesSUCCESS"],
         [preclaim(entries=["Ticket"] * 1000)])
    case("deletable_cap_1001_too_big",
         ["tefTOO_BIG"],
         [preclaim(entries=["Ticket"] * 1001)])
    case("cap_vs_blocker_order",
         ["tecHAS_OBLIGATIONS", "tefTOO_BIG"],
         [preclaim(entries=["Ticket"] * 1000 + ["Escrow"]),
          preclaim(entries=["Ticket"] * 1001 + ["Escrow"])])
    case("missing_directory_item_bad_ledger",
         ["tefBAD_LEDGER", "tecHAS_OBLIGATIONS"],
         [preclaim(entries=["Offer", None]),
          preclaim(entries=["Escrow", None])])
    case("doapply_credential_expired_first",
         ["tecEXPIRED", "tesSUCCESS"],
         [do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   cred_expired=True,
                   dst_flags=LSF["deposit_auth"],
                   account_preauthed=True)[0],
          do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   cred_expired=False)[0]])
    case("doapply_credential_deposit_auth",
         ["tecNO_PERMISSION", "tesSUCCESS"],
         [do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   dst_flags=LSF["deposit_auth"])[0],
          do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   dst_flags=LSF["deposit_auth"],
                   cred_preauthed=True)[0]])
    case("doapply_account_preauth_bypasses_credential_auth",
         ["tesSUCCESS"],
         [do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   dst_flags=LSF["deposit_auth"],
                   account_preauthed=True,
                   cred_preauthed=False)[0]])
    case("doapply_deposit_gate_skipped_without_credentials",
         ["tesSUCCESS", "tesSUCCESS"],
         [do_apply(5000000, 2000000, 10000000,
                   dst_flags=LSF["deposit_auth"])[0],
          do_apply(5000000, 2000000, 10000000, creds=["c1"],
                   cred_expired=True,
                   rules=dict(RULES, deposit_auth=False))[0]])
    case("doapply_cleanup_and_missing_account_failures",
         ["tefBAD_LEDGER", "tecHAS_OBLIGATIONS", "tefBAD_LEDGER",
          "tefBAD_LEDGER"],
         [do_apply(5000000, 2000000, 10000000,
                   cleanup_result="tefBAD_LEDGER")[0],
          do_apply(5000000, 2000000, 10000000,
                   cleanup_result="tecHAS_OBLIGATIONS")[0],
          do_apply(1, 0, 1, src_exists=False)[0],
          do_apply(1, 0, 1, dst_exists=False)[0]])
    case("transfer_balance_minus_fee",
         [("tesSUCCESS", 13000000, 0)],
         [do_apply(5000000, 2000000, 10000000)[:3]])
    case("transfer_exact_fee_zero_remaining",
         [("tesSUCCESS", 10000000, 0, LSF["password_spent"])],
         [do_apply(2000000, 2000000, 10000000,
                   dst_flags=LSF["password_spent"])])
    case("password_spent_rearmed_on_positive_transfer",
         [0, LSF["password_spent"] | LSF["deposit_auth"]],
         [do_apply(5000000, 2000000, 10000000,
                   dst_flags=LSF["password_spent"])[3],
          do_apply(2000000, 2000000, 10000000,
                   dst_flags=LSF["password_spent"]
                   | LSF["deposit_auth"])[3]])
    case("owner_dir_delete_failure_after_transfer",
         ["tecHAS_OBLIGATIONS", 13000000, 0],
         list(do_apply(5000000, 2000000, 10000000,
                       dir_delete_ok=False)[:3]))
    case("signer_master_regular_disabled",
         ["tesSUCCESS", "tefMASTER_DISABLED", "tesSUCCESS",
          "tefBAD_AUTH", "tefBAD_AUTH_MASTER"],
         [single_sign("A", "A"),
          single_sign("A", "A", master_disabled=True),
          single_sign("R", "A", regular="R"),
          single_sign("X", "A", regular="R"),
          single_sign("X", "A")])
    case("exact_result_codes",
         [-394, -299, -295, -279, -277, -276, -273, -196, -195,
          -192, -188, -186, -184, -183, -181, -97, -96, 0, 124,
          136, 139, 143, 148, 151, 152, 169, 193, 198],
         [CODES[k] for k in
          ["telINSUF_FEE_P", "temMALFORMED", "temBAD_FEE",
           "temDST_IS_SRC", "temINVALID", "temINVALID_FLAG",
           "temDISABLED", "tefBAD_AUTH", "tefBAD_LEDGER",
           "tefINTERNAL", "tefMASTER_DISABLED", "tefBAD_SIGNATURE",
           "tefNOT_MULTI_SIGNING", "tefBAD_AUTH_MASTER",
           "tefTOO_BIG", "terINSUF_FEE_B", "terNO_ACCOUNT",
           "tesSUCCESS", "tecNO_DST", "tecINSUFF_FEE",
           "tecNO_PERMISSION", "tecDST_TAG_NEEDED", "tecEXPIRED",
           "tecHAS_OBLIGATIONS", "tecTOO_SOON", "tecINCOMPLETE",
           "tecBAD_CREDENTIALS", "tecNO_DELEGATE_PERMISSION"]])
    digest = hashlib.sha256(json.dumps(
        CONSTANTS, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
    case("constants_canonical_sha256_full",
         EXPECTED_CONSTANTS_SHA256, digest)
    overall = all(c["pass"] for c in CASES)
    print(json.dumps({"cases": CASES,
                      "constants_canonical_sha256": digest,
                      "overall_pass": overall, "pinned_commit": PIN},
                     indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if overall else 'FAIL'}: "
          f"{sum(c['pass'] for c in CASES)}/{len(CASES)} cases passed",
          file=sys.stderr)
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
