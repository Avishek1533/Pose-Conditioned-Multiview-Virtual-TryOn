Instructions for pretrained checkpoints
-------------------------------------

1) Download the pretrained weights referenced in the repository README (Google Drive link).
2) Place the downloaded files and/or folders directly into the repository `checkpoints` folder:

   <repo_root>/checkpoints/
     ├─ some_model_folder/
     ├─ experiment_name.pth
     └─ another_checkpoint.pkl

3) Verify the files are detected by running the validator:

   python scripts/validate_checkpoints.py

   - The script will list found files/folders and suggest a value for `--name` to pass to test.py.
   - If the folder is missing or empty the script prints action steps to fix it.
