ControlLens local upload exercise
Extract the entire ZIP to a writable, non-synced folder. Use synthetic data only.
Install Python 3.11 or 3.12 with pip and venv. Internet is needed to install Python dependencies on first start.
Windows: double-click Start-Windows.cmd
macOS or Linux: run python3 start_local.py in this folder.
Keep the terminal open. Use Ctrl+C to stop the server.
Open http://127.0.0.1:8765/login?demo=apd01
Sign in with shirish@controllens.local and Demo#12345.
If already signed in, open http://127.0.0.1:8765/controls/1?view=documents

APD-01-SAP > Documents > Choose File > examples/APD-01-Approval.txt
Use Design / walkthrough and click Upload. Check the storage receipt.
To reopen it, click Storage & source map next to the document.
The original is copied into demo-data/storage/1/1/ with a hash prefix.
The SQLite database is demo-data/controllens.db. Do not move files separately.
Removing evidence in the app does not erase the stored file or history.
For a complete reset, stop the demo, then move the demo-data folder aside.
This is a local test build with demo credentials and offline keyword processing.
No live external AI calls. No enterprise encryption or tenant isolation is implied.
