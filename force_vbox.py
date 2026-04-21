import os
import subprocess
import sys

def run_cmd(command):
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return None

def main():
    if os.geteuid() != 0:
        print("!!! Trebuie sa rulezi acest script ca ROOT (sau cu sudo) !!!")
        sys.exit(1)

    print("--- Diagnosticare VirtualBox Guest Additions ---")

    # 1. Verificam daca dispozitivul CD-ROM exista
    devices = ["/dev/cdrom", "/dev/sr0", "/dev/sr1"]
    mount_point = "/mnt/vbox_cd"
    
    if not os.path.exists(mount_point):
        os.makedirs(mount_point)

    mounted = False
    for dev in devices:
        if os.path.exists(dev):
            print(f"Incercur montarea {dev}...")
            if run_cmd(f"mount {dev} {mount_point}") is not None:
                mounted = True
                print(f"Succes! Montat pe {dev}")
                break

    if not mounted:
        print("EROARE: Nu am gasit CD-ul VirtualBox.")
        print("Mergi in meniul ferestrei: Devices -> Insert Guest Additions CD Image.")
        print("Apoi ruleaza scriptul din nou.")
        sys.exit(1)

    # 2. Instalam dependintele
    print("Instalam dependintele necesare...")
    run_cmd("apt update && apt install -y build-essential dkms linux-headers-$(uname -r)")

    # 3. Rulam instalarea
    print("Rulam VBoxLinuxAdditions.run...")
    installer = os.path.join(mount_point, "VBoxLinuxAdditions.run")
    if os.path.exists(installer):
        # Folosim --force pentru a ignora lipsa interfetei grafice
        process = subprocess.Popen([installer, "--force"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for line in process.stdout:
            print(line, end="")
        process.wait()
    else:
        print("Fisierul de instalare nu a fost gasit pe CD.")

    # 4. Curatenie
    run_cmd(f"umount {mount_point}")
    print("\n--- Gata! Reporneste sistemul cu comanda 'reboot' ---")

if __name__ == "__main__":
    main()