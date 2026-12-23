# Postfiatd AccountDelete lifecycle: source-traced evidence

Pinned upstream: postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line
citations below were verified by grep/direct reads on a local
checkout of that commit. Labels: [FAKTA] verified in source,
[ESTIMASI] modelled/reported number, [ANALISIS] interpretation.
Harness: `harness/model.py`, 44 cases, synthetic stdlib model;
it does not execute postfiatd code or observe any ledger.
Transactor paths below are `src/xrpld/app/tx/detail/` and macro
paths `include/xrpl/protocol/detail/` unless given in full.
DeleteAccount.cpp is 445 lines; DeleteAccount.h declares the
class at DeleteAccount.h:27-52, ConsequencesFactory Blocker
at :30, alias AccountDelete at :52.

## A1. Type, fields, flags, gates, generic order

[FAKTA] ttACCOUNT_DELETE is type 21 (transactions.macro:
319-327): Delegation::notDelegatable, feature field
`uint256{}` (no tx-type feature gate; gating is in
checkExtraFeatures, A2), privilege mustDeleteAcct.
Template fields: sfDestination soeREQUIRED; sfDestinationTag
and sfCredentialIDs soeOPTIONAL (transactions.macro:324-326).
There is no amount field: the transferred amount is derived
from the source balance after fee (A7) [ANALISIS].
Field widths (sfields.macro): sfSequence UINT32 :70,
sfOwnerCount UINT32 :79, sfDestinationTag UINT32 :80,
sfBalance AMOUNT :253, sfAccount ACCOUNT :324, sfDestination
ACCOUNT :326, sfRegularKey ACCOUNT :331, sfCredentialIDs
VECTOR256 :356. AccountRoot is ltACCOUNT_ROOT 0x0061
(ledger_entries.macro:148-173) with sfAccount, sfSequence,
sfBalance, sfOwnerCount, sfPreviousTxnID, sfPreviousTxnLgrSeq
required; sfRegularKey, sfTicketCount, sfNFTokenMinter,
sfFirstNFTokenSequence optional; sfMintedNFTokens and
sfBurnedNFTokens soeDEFAULT.
[FAKTA] DeleteAccount defines no getFlagsMask override
(DeleteAccount.h:27-52), so the generic mask applies:
tfUniversalMask = ~(tfFullyCanonicalSig 0x80000000 |
tfInnerBatchTxn 0x40000000) (TxFlags.h:60-63;
Transactor.cpp:303-306). Any other flag bit returns
temINVALID_FLAG in preflight1 (Transactor.cpp:87-93) before
the specific preflight. Ledger bits read here:
lsfPasswordSpent 0x00010000, lsfRequireDestTag 0x00020000,
lsfDisableMaster 0x00100000, lsfDepositAuth 0x01000000
(LedgerFormats.h:125-136); credential lsfAccepted
0x00010000 (LedgerFormats.h:204).
[FAKTA] Feature defaults (features.macro): Credentials :61,
fixNFTokenRemint :88, DeletableAccounts :110, DepositPreauth
:119, DepositAuth :124, all Supported::yes VoteBehavior::
DefaultYes; NonFungibleTokensV1 :141 Supported::yes
VoteBehavior::Obsolete. Defaults are source defaults, not
activation claims [ANALISIS].
[FAKTA] Generic preflight order (Transactor.h:410-435):
tx-type feature (none here), checkExtraFeatures, preflight1
with getFlagsMask, specific preflight, preflight2,
preflightSigValidated (no override, Transactor.cpp:308-312).
Generic preclaim order (applySteps.cpp:171-234):
checkSeqProxy, checkPriorTxAndLastLedger, checkSign,
checkFee with calculateBaseFee, checkPermission, specific
preclaim. checkPermission is the Transactor default
(Transactor.cpp:315-327): no sfDelegate means tesSUCCESS;
a present delegate needs a delegate entry or
tecNO_DELEGATE_PERMISSION, despite the type being
notDelegatable in the macro [ANALISIS: the macro value
governs delegation setup; the generic check still runs].

## A2. checkExtraFeatures and preflight

[FAKTA] checkExtraFeatures (DeleteAccount.cpp:42-52) returns
false, which the generic layer maps to temDISABLED
(Transactor.h:419-420), when featureDeletableAccounts is
disabled, or when sfCredentialIDs is present while
featureCredentials is disabled. DeletableAccounts is checked
first; the credential gate only bites when the field is
present.
[FAKTA] preflight (DeleteAccount.cpp:55-66) has exactly two
checks in order: sfAccount == sfDestination returns
temDST_IS_SRC; then credentials::checkFields errors
propagate. checkFields (src/libxrpl/ledger/
CredentialHelpers.cpp:125-149): absent field passes; empty
array, more than maxCredentialsArraySize 8
(include/xrpl/protocol/Protocol.h:247), or duplicate IDs
return temMALFORMED. Eight distinct IDs pass; nine fail.
Self-destination therefore beats a malformed credential
array, and a bad flag bit beats both (A1). No destination
existence, balance, sequence, or obligation check happens
in preflight [ANALISIS].

## A3. Fee: one owner reserve

[FAKTA] calculateBaseFee (DeleteAccount.cpp:69-73) returns
calculateOwnerReserveFee, which is view.fees().increment,
one owner-reserve increment (Transactor.cpp:350-367), with
an assert that increment exceeds 100x base fee. Unlike the
generic base fee (Transactor.cpp:331-346), signer count does
not raise it: multisigning does not change the base fee for
this type [ANALISIS from the two functions].
[FAKTA] checkFee (Transactor.cpp:380-441): non-native or
negative fee temBAD_FEE; on an open ledger fee below the
load-scaled minimum (minimumFee, Transactor.cpp:370-377)
returns telINSUF_FEE_P; zero fee then passes the balance
test; missing fee-payer account terNO_ACCOUNT; balance
below fee returns tecINSUFF_FEE on a closed ledger with
non-zero balance, otherwise terINSUF_FEE_B. So an account
whose balance is below one owner reserve cannot delete
itself even though deletion would release reserves: the fee
is charged from balance first (payFee, A7) and no reserve
credit offsets it in this code path [ANALISIS]. Equal
balance and fee passes, leaving zero to transfer (A7).

## A4. Preclaim: destination, credentials, deposit authorization

[FAKTA] preclaim (DeleteAccount.cpp:231-363) branch order:
(1) destination account missing: tecNO_DST (:236-239).
AccountDelete never creates the destination, whatever the
source balance: there is no reserve-based creation branch
[ANALISIS]. (2) Destination lsfRequireDestTag without
sfDestinationTag: tecDST_TAG_NEEDED (:241-242); tag value 0
counts as present. (3) credentials::valid errors (:245-247):
missing credential, subject not the source account, or
unaccepted credential each return tecBAD_CREDENTIALS
(CredentialHelpers.cpp:155-193); expiry is explicitly
deferred to doApply. (4) Only when sfCredentialIDs is
absent: destination lsfDepositAuth under featureDepositAuth
without a deposit-preauth entry for (destination, source)
returns tecNO_PERMISSION (:251-260). With credentials
present the deposit check is postponed to doApply so
expired credentials can be handled there (:249-250).
(5) Source account missing: terNO_ACCOUNT (:262-266),
after all destination checks. In practice checkSign and
checkFee run earlier (A1), so this is a backstop
[ANALISIS].

## A5. Preclaim: NFT obligations, sequence age, remint guard

[FAKTA] Under featureNonFungibleTokensV1 (:268-285):
sfMintedNFTokens != sfBurnedNFTokens returns
tecHAS_OBLIGATIONS (issued NFTs still resident), and any
NFTokenPage in the account's page range also returns
tecHAS_OBLIGATIONS (owned NFTs). With the feature disabled
both checks are skipped entirely.
[FAKTA] Sequence age (:287-295): seqDelta is 255; account
sfSequence + 255 > current ledger sequence returns
tecTOO_SOON. Boundary: sequence exactly ledger-255 passes
(sum equals ledger, not greater); ledger-254 fails. The
comment states the purpose: prevent replay if the account
is resurrected after deletion. The account Sequence is
used, not the transaction Sequence.
[FAKTA] Under fixNFTokenRemint (:297-312):
(sfFirstNFTokenSequence or 0) + (sfMintedNFTokens or 0) +
255 > ledger sequence also returns tecTOO_SOON, guarding
against duplicate NFTokenIDs after re-creation with
authorized minting. Absent fields default to 0, so an
account that never minted is bounded only by the plain
sequence check; at ledger 255 with sequence 0 both sums
equal 255 and pass.

## A6. Obligations: deletable types, blockers, cap, traversal

[FAKTA] nonObligationDeleter (DeleteAccount.cpp:201-226)
maps exactly nine ledger entry types to deleters:
ltOFFER 0x006f (ledger_entries.macro:245), ltSIGNER_LIST
0x0053 (:122), ltTICKET 0x0054 (:136), ltDEPOSIT_PREAUTH
0x0070 (:264), ltNFTOKEN_OFFER 0x0037 (:45), ltDID 0x0049
(:80), ltORACLE 0x0080 (:439), ltCREDENTIAL 0x0081 (:455),
ltDELEGATE 0x0083 (:482). Every other type returns nullptr
and blocks deletion. Representative blockers by type value:
ltCHECK 0x0043, ltNFTOKEN_PAGE 0x0050, ltRIPPLE_STATE
0x0072 (trust lines), ltESCROW 0x0075, ltPAYCHAN 0x0078,
ltAMM 0x0079, ltMPTOKEN_ISSUANCE 0x007e, ltMPTOKEN 0x007f,
ltPERMISSIONED_DOMAIN 0x0082, ltVAULT 0x0084
(ledger_entries.macro:61,108,295,347,369,391,407,426,470,
494). A trust line therefore blocks deletion even at zero
balance, because the check is by entry type, not balance
[ANALISIS].
[FAKTA] Traversal (:314-362): empty owner directory
returns tesSUCCESS immediately (dirIsEmpty, :317-318);
missing first directory entry also tesSUCCESS (:326-328).
Otherwise entries are walked with cdirFirst/cdirNext; a
directory index pointing at a missing object returns
tefBAD_LEDGER (:335-346); a blocking type returns
tecHAS_OBLIGATIONS at first encounter (:351-352); each
deletable entry increments a counter and exceeding
maxDeletableDirEntries 1000 (Protocol.h:69) returns
tefTOO_BIG (:354-357). Exactly 1000 deletable entries
pass; 1001 fail. Order matters: a blocker as the 1001st
entry returns tecHAS_OBLIGATIONS (type check before
counting), while 1001 deletable entries before a blocker
return tefTOO_BIG without reaching it.

## A7. doApply: deposit recheck, cleanup, transfer, erase

[FAKTA] doApply (DeleteAccount.cpp:366-443): missing source
or destination at apply time returns tefBAD_LEDGER
(:377-378). If featureDepositAuth is enabled and
sfCredentialIDs is present, verifyDepositPreauth runs
(:380-387; CredentialHelpers.cpp:361-394): expired
credentials are removed and return tecEXPIRED first, even
if account preauth exists; then, for a deposit-auth
destination, an account deposit-preauth entry passes,
otherwise credential-based preauth must exist or
tecNO_PERMISSION (authorizedDepositPreauth,
CredentialHelpers.cpp:236-261). Without credentials this
recheck is skipped because preclaim already decided (A4);
with featureDepositAuth disabled, expired credentials do
not block doApply through this path [ANALISIS].
[FAKTA] Cleanup: cleanupOnAccountDelete
(src/libxrpl/ledger/View.cpp:3414-3493) walks the owner
directory and calls the per-type deleter
(DeleteAccount.cpp:390-413); a deleter error propagates
unchanged (:414-415), a missing directory object returns
tefBAD_LEDGER (View.cpp:3437-3446), and an undeletable type
that preclaim somehow missed returns tecHAS_OBLIGATIONS
(:404-411). The optional maxNodesToDelete cap that yields
tecINCOMPLETE (View.cpp:3432-3433; View.h:1127-1138) is
not passed by DeleteAccount, so the 1000-entry preclaim cap
is the only count limit [ANALISIS].
[FAKTA] Transfer (:417-424): destination balance increases
by mSourceBalance, source decreases by the same, and
ctx.deliver(mSourceBalance) records the delivered amount
(ApplyContext.h:102-107). mSourceBalance is the balance
after fee deduction in payFee (Transactor.cpp:445-477,
688), so the destination receives balance minus fee paid,
and the source ends at exactly zero (asserted :422-424).
Then the owner directory root is deleted; failure returns
tecHAS_OBLIGATIONS (:428-433), after the balance fields
were already mutated in the sandbox [ANALISIS: whether
that mutation commits is a framework property, see below].
If the transferred amount is positive and the destination
has lsfPasswordSpent, the flag is cleared, re-arming the
password-change fee (:435-437); a zero transfer does not
clear it. Finally view.update(dst) and view.erase(src)
(:439-440) and tesSUCCESS.
[FAKTA] Invariant: a successful mustDeleteAcct transaction
must delete exactly one account root
(InvariantCheck.cpp:462-486); zero or multiple deletions
fail the invariant.

## A8. Signer, regular key, multisign interaction

[FAKTA] Signing is generic: checkSign
(Transactor.cpp:708-787) routes sfSigners to checkMultiSign
and otherwise single-signs. checkSingleSign
(Transactor.cpp:833-891): master key passes unless
lsfDisableMaster (tefMASTER_DISABLED); regular key
(sfRegularKey) passes; any other key returns tefBAD_AUTH
when a regular key is set, tefBAD_AUTH_MASTER when none is.
A regular-key signer can therefore delete the account;
DeleteAccount adds no signer restriction of its own
[ANALISIS]. checkMultiSign (Transactor.cpp:894-...) requires
an existing SignerList (else tefNOT_MULTI_SIGNING) and
quorum weight; the SignerList entry itself is a deletable
non-obligation (A6), so multisigned deletion removes the
signer list as part of cleanup. Pseudo-account signers are
rejected in checkSign under featureLendingProtocol
(Transactor.cpp:715-723, tefBAD_AUTH).

## Negative cases summary

[FAKTA] Amendment-blocked: DeletableAccounts off, or
credentials present with Credentials off, temDISABLED.
Self destination temDST_IS_SRC. Bad flag temINVALID_FLAG.
Empty/duplicate/oversized credential array temMALFORMED.
Fee below owner reserve on open ledger telINSUF_FEE_P;
balance below fee tecINSUFF_FEE (closed, non-zero) or
terINSUF_FEE_B. Nonexistent destination tecNO_DST with no
creation at any balance. Missing destination tag
tecDST_TAG_NEEDED. Bad credential tecBAD_CREDENTIALS.
Deposit-auth destination without preauth tecNO_PERMISSION
(preclaim without credentials, doApply with credentials);
expired credential tecEXPIRED. Issued-or-owned NFT
obligations tecHAS_OBLIGATIONS. Too-young account or
remint window tecTOO_SOON. Blocking entry types (trust
line, escrow, pay channel, check, MPT, vault, and every
type outside the nine deletable) tecHAS_OBLIGATIONS.
1001 deletable entries tefTOO_BIG. Corrupt directory
tefBAD_LEDGER. Each is a harness case or a documented-only
row in INDEX.md.

## What this does not prove

[ANALISIS] This pack traces source at one pinned commit and
models branch order in Python. It does not execute
postfiatd, does not observe any ledger or live amendment
activation state, and does not prove fee load scaling,
sequence proxy, consensus, or sandbox commit/rollback
behaviour beyond the cited generic order; in particular
whether tec outcomes commit fee, sequence, cleanup, or the
balance mutation before the directory-delete failure is a
framework property this pack does not establish. Per-type
deleter internals (offer, signer list, ticket, deposit
preauth, NFToken offer, DID, oracle, credential, delegate)
are documented from their dispatch sites, not re-derived.
Directory page structure, keylet derivation, credential
expiry time source, and multisign quorum arithmetic are
cited only where they decide an AccountDelete-visible
result. Amendment Supported/vote defaults are source
defaults, not activation claims; gated branches are
reported for both states.
