# Stream the ClearPass image onto the VM's boot volume

The KVM zip's single member inflates to about 45 GiB. Never materialise it: send
the ~5 GB compressed zip over `ssh`, inflate on the hypervisor, and write
straight to the guest's `scsi0` volume. This uses standard tools only
(`unzip`, `ssh`, `bsdtar`, `dd`, `cksum`); the skill ships no helper program.

## 1. Read the expected size and CRC32 (workstation)

Check the zip against the vendor-published checksum first (SKILL.md, step 1).
The values below check the write only, not where the zip came from.

```bash
unzip -lv <zip>
```

Note the member's `Length` (uncompressed bytes) and `CRC-32` (hex). These are the
reference values for step 4.

## 2. Prerequisite on the Proxmox host

`bsdtar` comes from the Debian package `libarchive-tools`. If
`ssh root@<host> 'command -v bsdtar'` prints nothing, `apt install
libarchive-tools` on the PVE host is a **host change and needs operator
approval** before you run it.

**[unverified]** that `bsdtar` streams a Zip64 member of this size from stdin.
The original run used a Python helper, not `bsdtar`. If `bsdtar` rejects the
stream, stop and report; do not improvise a different writer against the volume.

## 3. Stream and write

Resolve the target, gate on size, and write **in one remote shell**: a shell
variable does not survive into a second `ssh`, and a half-resolved path is how a
destructive write goes to the wrong volume. **Never hardcode
`vm-<vmid>-disk-0`**: `efidisk0` is allocated before `scsi0` and takes that name.

```bash
ssh root@<host> 'set -eu -o pipefail
VOL=$(qm config <vmid> | sed -n "s/^scsi0: \([^,]*\).*/\1/p")
DEV=$(pvesm path "$VOL")
echo "scsi0 -> $VOL -> $DEV"
# pvesm path yields a block device on LVM/ZFS and a regular file on dir/NFS.
if [ -b "$DEV" ]; then SIZE=$(blockdev --getsize64 "$DEV")
else SIZE=$(stat -c %s "$DEV"); fi
[ "$SIZE" = "<uncompressed-bytes>" ] || { echo "size $SIZE != image"; exit 1; }
bsdtar -xOf - | dd of="$DEV" bs=4M oflag=direct conv=fsync status=progress
' < <zip>
```

`pipefail` makes the remote shell exit non-zero when `bsdtar` fails, not only
when `dd` does. The CRC32 check in step 4 is still the gate.

On file-backed storage the volume must be **raw** (`qemu-img info "$DEV"`); a
qcow2 volume is not a valid target for a raw block-level write.

## 4. Verify independently before booting

`dd` reports success on a truncated stream, so check the written bytes against
the zip's recorded size and CRC32. Run in a remote shell that re-resolves `DEV`
the same way as step 3.

First confirm the host's `cksum` supports it: `cksum --help | grep crc32b`.
`cksum -a crc32b` needs GNU coreutils 9.6 or newer. PVE 9 (Debian 13) ships 9.7
**[unverified]**. If it is missing, stop; do not substitute a weaker check.

```bash
ssh root@<host> 'set -eu -o pipefail
VOL=$(qm config <vmid> | sed -n "s/^scsi0: \([^,]*\).*/\1/p")
DEV=$(pvesm path "$VOL")
head -c <uncompressed-bytes> "$DEV" | cksum -a crc32b   # prints: <crc-decimal> <bytes>
'
printf '%d\n' 0x<crc32-hex>                              # on the workstation
```

`cksum` prints the CRC as **decimal**, so convert the zip's hex value with the
`printf` above and compare. Sanity check of the method (verified locally):
`printf abc | cksum -a crc32b` prints `891568578 3`, and
`891568578 == 0x352441c2`, the CRC32 of `abc`.

**Pass only if both the byte count and the CRC match.** On any mismatch do not
boot the guest: re-stream, then verify again. Finish with `fdisk -l "$DEV"`;
expect a GPT with p1 200M EFI System, p2 1G Linux filesystem, p3 1M BIOS boot
and p4 LVM.
