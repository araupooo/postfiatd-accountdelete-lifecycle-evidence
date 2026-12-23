# Claim index — AccountDelete lifecycle

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, macros
`include/xrpl/protocol/detail/`, helpers as cited.

| Claim | Citation; harness case | Status |
|---|---|---|
| Tx type 21, notDelegatable, mustDeleteAcct, uint256{} feature, Blocker consequences (A1) | transactions.macro:319-327; DeleteAccount.h:27-52; constants_and_types | documented-only |
| AccountRoot ltACCOUNT_ROOT 0x0061 required/optional/default (A1) | ledger_entries.macro:148-173; constants_and_types | documented-only |
| Field widths UINT32/AMOUNT/ACCOUNT/VECTOR256 (A1) | sfields.macro:70,79,80,253,324,326,331,356 | documented-only |
| No flags-mask override; universal pair only, temINVALID_FLAG first (A1,A2) | DeleteAccount.h:27-52; TxFlags.h:60-63; Transactor.cpp:87-93,303-306; flags_universal_mask_only | verified |
| Ledger bits password-spent/dest-tag/disable-master/deposit-auth/accepted (A1) | LedgerFormats.h:125-136,204 | documented-only |
| Feature defaults Credentials/fixNFTokenRemint/DeletableAccounts/DepositPreauth/DepositAuth DefaultYes, NFT V1 Obsolete (A1) | features.macro:61,88,110,119,124,141 | documented-only |
| Generic preflight order (A1) | Transactor.h:410-435 | documented-only |
| Generic preclaim order seq/prior/sign/fee/permission/preclaim (A1) | applySteps.cpp:171-234 | documented-only |
| Default checkPermission delegate entry tecNO_DELEGATE_PERMISSION (A1) | Transactor.cpp:315-327 | documented-only |
| DeletableAccounts off temDISABLED (A2) | DeleteAccount.cpp:42-52; check_extra_features_deletable_off | verified |
| CredentialIDs present with Credentials off temDISABLED, absent passes (A2) | DeleteAccount.cpp:47-49; check_extra_features_credentials_gate | verified |
| Self destination temDST_IS_SRC (A2) | DeleteAccount.cpp:57-59; preflight_self_destination | verified |
| Credential array empty/duplicate temMALFORMED (A2) | CredentialHelpers.cpp:125-149; preflight_credential_fields | verified |
| Credential array 8 passes, 9 temMALFORMED (A2) | Protocol.h:247; preflight_credential_bounds | verified |
| Preflight order flag, self, credentials (A2) | DeleteAccount.cpp:55-66; preflight_branch_order | verified |
| Base fee one owner-reserve increment, signer count unread (A3) | DeleteAccount.cpp:69-73; Transactor.cpp:331-346,350-367; base_fee_one_owner_reserve | verified |
| Open-ledger fee below minimum telINSUF_FEE_P, equal passes (A3) | Transactor.cpp:380-441; check_fee_open_insufficient | verified |
| Balance below fee tecINSUFF_FEE closed non-zero, else terINSUF_FEE_B (A3) | Transactor.cpp:420-439; check_fee_balance_below_fee | verified |
| Non-native/negative fee temBAD_FEE, zero fee passes, missing payer terNO_ACCOUNT (A3) | Transactor.cpp:380-441; check_fee_bad_and_zero | verified |
| Nonexistent destination tecNO_DST, never created (A4) | DeleteAccount.cpp:236-239; preclaim_nonexistent_dst_no_creation | verified |
| RequireDestTag without tag tecDST_TAG_NEEDED, tag 0 present (A4) | DeleteAccount.cpp:241-242; preclaim_dest_tag_needed | verified |
| Credential missing/wrong subject/unaccepted tecBAD_CREDENTIALS (A4) | CredentialHelpers.cpp:155-193; preclaim_credentials_valid | verified |
| Deposit-auth without credentials or preauth tecNO_PERMISSION (A4) | DeleteAccount.cpp:251-260; preclaim_deposit_auth_no_credentials | verified |
| Deposit-auth gate off with featureDepositAuth disabled (A4) | DeleteAccount.cpp:254-255; preclaim_deposit_auth_feature_off | verified |
| Credentials present postpones deposit check to doApply (A4,A7) | DeleteAccount.cpp:249-251; preclaim_credentials_postpone_deposit_auth | verified |
| Preclaim branch order dst, tag, credentials, deposit, source (A4) | DeleteAccount.cpp:231-266; preclaim_branch_order_dst_first | verified |
| Minted != burned NFT tecHAS_OBLIGATIONS, equal passes (A5) | DeleteAccount.cpp:268-274; nft_minted_burned_obligation | verified |
| Owned NFTokenPage tecHAS_OBLIGATIONS (A5) | DeleteAccount.cpp:276-284; nft_page_obligation | verified |
| NFT checks skipped when featureNonFungibleTokensV1 off (A5) | DeleteAccount.cpp:268; nft_gate_off_skips_obligations | verified |
| Sequence +255 boundary tecTOO_SOON, equal passes (A5) | DeleteAccount.cpp:287-295; sequence_too_soon_boundary | verified |
| fixNFTokenRemint first+minted+255 boundary (A5) | DeleteAccount.cpp:297-312; fix_remint_too_soon | verified |
| Absent FirstNFTokenSequence/Minted default 0 (A5) | DeleteAccount.cpp:308-311; fix_remint_absent_fields_default_zero | verified |
| Nine deletable types and empty directory pass (A6) | DeleteAccount.cpp:201-226,314-318; obligations_deletable_types_and_empty_dir | verified |
| Blocking types incl trust line/escrow/paychan/check/MPT/vault (A6) | DeleteAccount.cpp:223-224,351-352; ledger_entries.macro:61,108,295,347,369,391,407,426,470,494; obligations_blocking_types | verified |
| Mixed traversal first blocker decides (A6) | DeleteAccount.cpp:330-360; obligations_mixed_traversal_order | verified |
| Exactly 1000 deletable entries pass (A6) | Protocol.h:69; DeleteAccount.cpp:354-357; deletable_cap_1000_passes | verified |
| 1001 deletable entries tefTOO_BIG (A6) | DeleteAccount.cpp:356-357; deletable_cap_1001_too_big | verified |
| Blocker at 1001st obligations, 1001 deletable first too-big (A6) | DeleteAccount.cpp:348-357; cap_vs_blocker_order | verified |
| Missing directory object tefBAD_LEDGER (A6) | DeleteAccount.cpp:335-346; missing_directory_item_bad_ledger | verified |
| Expired credential tecEXPIRED before preauth pass (A7) | CredentialHelpers.cpp:361-394; doapply_credential_expired_first | verified |
| Credential deposit preauth required tecNO_PERMISSION (A7) | CredentialHelpers.cpp:381-391,236-261; doapply_credential_deposit_auth | verified |
| Account preauth bypasses credential preauth (A7) | CredentialHelpers.cpp:385-389; doapply_account_preauth_bypasses_credential_auth | verified |
| Deposit recheck skipped without credentials or feature off (A7) | DeleteAccount.cpp:380-381; doapply_deposit_gate_skipped_without_credentials | verified |
| Cleanup deleter error propagates, missing src/dst tefBAD_LEDGER (A7) | DeleteAccount.cpp:377-378,390-415; View.cpp:3414-3493; doapply_cleanup_and_missing_account_failures | verified |
| Transfer balance minus fee, source zero, delivered recorded (A7) | DeleteAccount.cpp:417-424; Transactor.cpp:445-477; transfer_balance_minus_fee | verified |
| Exact-fee zero remaining, password flag kept (A7) | DeleteAccount.cpp:435-437; transfer_exact_fee_zero_remaining | verified |
| PasswordSpent cleared only on positive transfer (A7) | DeleteAccount.cpp:435-437; password_spent_rearmed_on_positive_transfer | verified |
| Owner-dir delete failure tecHAS_OBLIGATIONS after transfer (A7) | DeleteAccount.cpp:426-433; owner_dir_delete_failure_after_transfer | verified |
| Exactly one account root deleted invariant (A7) | InvariantCheck.cpp:462-486 | documented-only |
| Master/regular/disabled/other signer outcomes (A8) | Transactor.cpp:833-891; signer_master_regular_disabled | verified |
| Multisign requires SignerList, quorum; signer list deletable (A8,A6) | Transactor.cpp:894-...; DeleteAccount.cpp:207-208 | documented-only |
| Exact TER values (A1-A8) | TER.h:57,87,92,108,110,111,114,169,170,173,177,179,181,182,184,216,217,244,290,302,305,309,314,317,318,335,359,364; exact_result_codes | documented-only |
