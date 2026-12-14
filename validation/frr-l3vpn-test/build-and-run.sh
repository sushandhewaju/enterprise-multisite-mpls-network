#!/bin/bash
# Builds a tiny VM (Ubuntu kernel with MPLS + VRF) and runs lab.sh inside it under QEMU.
# Needs root on Ubuntu 24.04: apt install qemu-system-x86 busybox-static cpio zstd frr tcpdump iproute2 iputils-ping
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); K=6.8.0-155-generic; R=$W/root
cd $W; apt-get download -qq linux-image-$K linux-modules-$K linux-modules-extra-$K
for f in *.deb; do dpkg-deb -x $f k; done
mkdir -p $R/{bin,dev,proc,sys,tmp,etc/frr,var/run/frr,var/tmp,var/lib/frr,run,usr/lib/frr,usr/bin,usr/sbin,mods}
cp /bin/busybox $R/bin/; for a in tail grep sh mount insmod poweroff sleep cat grep awk mkdir touch chown kill printf; do ln -sf busybox $R/bin/$a; done
copy(){ for f in "$@"; do mkdir -p $R$(dirname $f); cp -L $f $R$f; for l in $(ldd $f 2>/dev/null | grep -o '/[^ )]*'); do mkdir -p $R$(dirname $l); cp -L $l $R$l; done; done; }
copy $(command -v bash) $(command -v ip) $(command -v vtysh) $(command -v ping) $(command -v tcpdump)
for d in mgmtd zebra ospfd ldpd bgpd; do [ -x /usr/lib/frr/$d ] && copy /usr/lib/frr/$d; done
for x in $(find /usr/lib/x86_64-linux-gnu/frr /usr/lib/x86_64-linux-gnu/libyang* -name '*.so*' 2>/dev/null); do copy $x; done
[ -d /usr/share/yang ] && { mkdir -p $R/usr/share; cp -r /usr/share/yang $R/usr/share/; }
cp /etc/passwd /etc/group $R/etc/; echo 'passwd: files' > $R/etc/nsswitch.conf
copy /lib/x86_64-linux-gnu/libnss_files.so.2
# permissive PAM so vtysh runs inside the throwaway VM
mkdir -p $R/etc/pam.d
for f in frr other; do printf 'auth sufficient pam_permit.so\naccount sufficient pam_permit.so\nsession sufficient pam_permit.so\n' > $R/etc/pam.d/$f; done
copy /usr/lib/x86_64-linux-gnu/security/pam_permit.so
M=k/lib/modules/$K/kernel
for m in drivers/net/veth drivers/net/vrf net/ipv4/ip_tunnel net/mpls/mpls_gso net/mpls/mpls_router net/mpls/mpls_iptunnel; do
  [ -f $M/$m.ko.zst ] && zstd -qdc $M/$m.ko.zst > $R/mods/$(basename $m).ko; done
cp $HERE/lab.sh $R/lab.sh
cat > $R/init <<'INIT'
#!/bin/sh
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
mount -t proc proc /proc; mount -t sysfs sys /sys; mount -t devtmpfs dev /dev; mkdir -p /run/netns; [ -e /var/run ] || ln -s /run /var/run
for m in veth vrf ip_tunnel mpls_gso mpls_router mpls_iptunnel; do [ -f /mods/$m.ko ] && insmod /mods/$m.ko; done
/usr/bin/bash /lab.sh; poweroff -f
INIT
chmod +x $R/init
(cd $R && find . | cpio -o -H newc --quiet | gzip -1) > initrd.gz
timeout 290 qemu-system-x86_64 -accel tcg -m 1536 -nographic -no-reboot -kernel k/boot/vmlinuz-$K -initrd initrd.gz -append "console=ttyS0 rdinit=/init quiet panic=1"
