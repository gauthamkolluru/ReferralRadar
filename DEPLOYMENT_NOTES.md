## Option 2: Cloud VM (GCP/AWS)
- Provision a small VM (1 vCPU / 1-2 GB RAM)
- Install Chrome + ChromeDriver (or rely on Selenium Manager)
- Copy project files, create `.env` on the VM
- Use `systemd` timer or cron to run `python main.py --run-once`
- Ensure Chrome has a persistent profile directory for authentication
- Recommended: use a dedicated VM user for the browser profile

## Option 3: Docker + Cloud Run
- Build a container with Chrome installed
- Store Chrome profile on a mounted volume (e.g., GCS FUSE or persistent disk)
- Use Cloud Scheduler to trigger the container daily
- This option needs careful handling of LinkedIn session persistence
- Headless mode may increase detection risk
