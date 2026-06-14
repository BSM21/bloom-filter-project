# HPC Instructions (VSC — wice cluster)

## What files to upload

Upload the entire project folder to your VSC home or data directory. The simplest way is to zip it and copy it over.

On your local machine, zip the project:

```bash
# Run this on your local machine
zip -r bloom-filter-project.zip bloom-filter-project/
```

Then copy to VSC using SCP (replace vsc38851 with your VSC number):

```bash
scp bloom-filter-project.zip vsc38851@login.hpc.kuleuven.be:/data/leuven/388/vsc38851/
```

Or use the VSC web portal (Open OnDemand) to upload the zip file directly.

## On the HPC login node

```bash
# Go to your data folder (replace vsc38851 with your number)
cd /data/leuven/388/vsc38851/

# Unzip the project
unzip bloom-filter-project.zip

# Go into the project folder
cd bloom-filter-project

# Install Python packages
pip install --user matplotlib pandas
```

## Create the job script

```bash
nano job.sh
```

Paste this into the editor:

```bash
#!/bin/bash
#SBATCH --job-name=bloom_filter
#SBATCH --output=output.txt
#SBATCH --time=00:15:00
#SBATCH --mem=2G
#SBATCH --clusters=mindwell
#SBATCH --account=lp_mindwell_pilot

python hpc_benchmark.py
```

Press `Ctrl+X`, then `Y`, then `Enter` to save.

## Submit the job

```bash
sbatch job.sh
```

## Check job status

```bash
squeue --clusters=wice -u $USER
```

## After the job finishes

The output is in `output.txt` in your project folder on VSC. Copy it back to your local machine:

```bash
scp vsc38851@login.hpc.kuleuven.be:/data/leuven/388/vsc38851/bloom-filter-project/output.txt hpc/output/
```

Then also copy the generated plots and CSV files back:

```bash
scp -r vsc38851@login.hpc.kuleuven.be:/data/leuven/388/vsc38851/bloom-filter-project/plots/ .
scp -r vsc38851@login.hpc.kuleuven.be:/data/leuven/388/vsc38851/bloom-filter-project/benchmarks/results/ benchmarks/
```

## Fixing the "Invalid account" error

If you get:
```
sbatch: error: Batch job submission failed: Invalid account or account/partition combination specified
```

Try these fixes one by one:

**Fix 1** — Check your correct account name:
```bash
sacctmgr show user $USER withassoc format=account
```

**Fix 2** — Remove `--clusters=wice` and let the system pick the default:
```bash
# Edit job.sh and remove the --clusters=wice line
nano job.sh
sbatch job.sh
```

**Fix 3** — Submit directly to wice without the clusters flag:
```bash
sbatch --clusters=wice --partition=batch --account=lp_h_ds_students job.sh
```
