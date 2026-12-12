# HASH LAB WEB — Team 7
A Streamlit web interface for the existing Python desktop project. The four core modules are unchanged. This is an educational demo, not a production authentication service. Use only fictional passwords and non-sensitive inputs. No password values are included in CSV exports. The demo registration is held in a server-side session, not a permanent database.

## Local run (optional)
`python -m pip install -r requirements.txt`

`python -m streamlit run app.py`

## Deploy publicly
1. Create a public GitHub repository and upload the contents of this folder, not the ZIP. Include app.py, sha256.py, avalanche.py, collision.py, password.py, requirements.txt and the .streamlit folder (if available) for the theme.
2. Sign in to https://share.streamlit.io/ with GitHub and choose Create app. Select this repository, branch main and app.py.
3. Deploy, then copy the actual assigned streamlit.app URL. Verify access in a private browser window before sharing.

The web app is not deployed by this archive. Public GitHub repositories expose source code. Confirm the team agrees before uploading.
