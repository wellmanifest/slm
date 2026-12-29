# Plan: ticket-007

Close the 3 non-closed `outputSchema` definitions in `operations/dockuri.json` (`slm_rules`, `slm_evaluate`, `slm_load`) while preserving `authority: "catalog_only_no_execution_grant"`, `grants_execution_authority: false`, and all 4 operation IDs/URIs/`inputSchema` definitions.

Add recursive `_assert_closed_schema` validation and live return-shape parity checks in `operations/test_dockuri_manifest.py` with zero skips and zero changes to `operations/slm.py`.
