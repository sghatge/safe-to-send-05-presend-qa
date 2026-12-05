# Deploy the Campaign QA showcase on Streamlit Community Cloud

## Prerequisites
- A GitHub account with access to this public repository.
- A Streamlit Community Cloud account.
- No secrets are required for the synthetic-data demo.

## Deploy
1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select **Create app**.
3. Choose repository: `sghatge/safe-to-send-05-presend-qa`.
4. Select branch: `main`.
5. Set the main file path to: `streamlit_app.py`.
6. Select **Deploy**.
7. Wait for the app build to complete, then open the generated app URL.
8. Test all three modes: synthetic market pack, single scenario, and custom test scenario.
9. Confirm JSON and CSV downloads work.

## Post-deployment verification
- Confirm the synthetic scenario pack loads.
- Confirm the clean HR example passes configured blocking checks.
- Confirm SI, AT, GR and HU examples show expected blocking findings.
- Confirm a warning-only case does not become a BLOCK under current engine semantics.
- Confirm downloads contain no personal or client data.
- Record the app URL and deployment date in the project release notes.

## Security and governance
The public app must remain synthetic-data-only. Do not add client names, recipient data, internal system URLs, credentials, proprietary campaign content or production connection strings. Do not connect ACC or any send endpoint. A PASS is not send authorization.

## Rollback
If the public app behaves unexpectedly:
1. Use Streamlit Community Cloud to reboot or revert the deployment to the last known good commit.
2. If a code defect is confirmed, revert the relevant Git commit or create a fix commit.
3. Re-run GitHub Actions and the synthetic scenario checks before redeploying.
