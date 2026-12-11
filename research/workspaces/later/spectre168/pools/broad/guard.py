"""Yield secondary computation to the primary if host memory is exhausted."""
import argparse
from pathlib import Path
import os,signal,subprocess,sys,time
import psutil


def guard(cmd,budget,available):
    proc=subprocess.Popen(cmd,start_new_session=True)
    parent=psutil.Process(proc.pid);peak=0
    try:
        while proc.poll() is None:
            try:workers=[parent,*parent.children(recursive=True)]
            except psutil.NoSuchProcess:break
            used=0
            for worker in workers:
                try:used+=worker.memory_full_info().pss
                except psutil.NoSuchProcess:pass
            peak=max(peak,used)
            if used>budget*2**20 or psutil.virtual_memory().available<available*2**20:
                print('Yielding optional secondary, used MiB',round(used/2**20),'available MiB',round(psutil.virtual_memory().available/2**20),flush=True)
                os.killpg(proc.pid,signal.SIGTERM);proc.wait();return 75
            time.sleep(1)
    finally:
        print('Secondary peak physical memory MiB',round(peak/2**20),flush=True)
    return proc.returncode


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--budget-mib',type=int,default=600);p.add_argument('--available-mib',type=int,default=2560);p.add_argument('cmd',nargs=argparse.REMAINDER);a=p.parse_args()
    sys.exit(guard(a.cmd,a.budget_mib,a.available_mib))
