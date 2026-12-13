Downloads, recovery image and flashing guide (official): https://giznp.com/moto-edge-50-neo-custom-rom-lineageos-23-2-vienna/

# LineageOS for Motorola Edge 50 Neo (vienna)

Unofficial LineageOS 23.2 (Android 16) for the Motorola Edge 50 Neo
(`vienna`, MediaTek Dimensity 7300 / MT6878).

## Repositories

| Tree | Repository |
| --- | --- |
| Device | https://github.com/ansipd/device_motorola_vienna (this repo, branch `lineage-23.2`) |
| Kernel (prebuilt modules/DTB/dtbo) | https://github.com/ansipd/device_motorola_vienna-kernel (branch `lineage-23.2`) |
| Vendor blobs | https://github.com/ansipd/vendor_motorola_vienna (branch `main`) |

> The vendor tree was extracted from stock firmware **W1UIS36H.39-25-8**
> (Android 16). Do not mix with Android 14 (39-5) blobs.

## Build

```bash
mkdir lineage && cd lineage
repo init -u https://github.com/LineageOS/android.git -b lineage-23.2
repo sync

git clone https://github.com/ansipd/device_motorola_vienna.git -b lineage-23.2 device/motorola/vienna
git clone https://github.com/ansipd/device_motorola_vienna-kernel.git -b lineage-23.2 device/motorola/vienna-kernel
git clone https://github.com/ansipd/vendor_motorola_vienna.git -b main vendor/motorola/vienna

# Pull LFS objects (MotCamera5.apk in device tree, libsdk_sr.so in vendor tree)
git -C device/motorola/vienna lfs pull
git -C vendor/motorola/vienna lfs pull

. build/envsetup.sh
lunch lineage_vienna-bp4a-userdebug
mka bacon
```

Output: `out/target/product/vienna/lineage-23.2-*-UNOFFICIAL-vienna.zip`

## Flashing (fastboot, slot a)

```bash
adb reboot bootloader
# LK fastboot first:
fastboot flash vbmeta_a vbmeta.img
fastboot flash vbmeta_system_a vbmeta_system.img
fastboot flash boot_a boot.img
fastboot flash init_boot_a init_boot.img
fastboot flash vendor_boot_a vendor_boot.img
fastboot reboot fastboot
# fastbootd:
fastboot flash dtbo_a dtbo.img
fastboot flash vendor_a vendor.img
fastboot flash product_a product.img
fastboot flash system_a system.img
fastboot flash system_ext_a system_ext.img
fastboot flash vendor_dlkm_a vendor_dlkm.img
fastboot flash system_dlkm_a system_dlkm.img
fastboot --set-active=a
fastboot reboot
```

Notes:

- **Never** relock the bootloader.
- `out/*.img` for system/product/system_ext are **sparse** images. Flash
  them directly with fastboot, or convert with `simg2img` first. Do **not**
  run `img2simg` on an already-sparse image — it corrupts the content and
  the device bootloops on dm-verity failure.
- Always flash `vbmeta.img` + `vbmeta_system.img` rebuilt from the *same*
  image set together with the dynamic partitions.
- Stock DTB/dtbo are used (malformed custom dtbo caused LK preflash
  rejections in earlier experiments).

## Camera notes

- Stock Motorola camera (`MotCamera5`, from 39-25-8 firmware) is included
  as a presigned privileged prebuilt (Git LFS) with the
  `com.motorola.motosignature` shared library and a hidden-API whitelist
  entry. Preview/zoom/photo/video verified.
- `ro.vendor.dp.bypass.mdp=1`: MT6878 MDP cannot rotate NV21 preview
  buffers; without this the HWC bliter aborts and restarts userspace.
- `debug.stagefright.c2inputsurface=-1`: required for Codec2 persistent
  input surfaces on Android 16 (legacy OMX was removed).
- `vendor.camera.siq.empty_lib=1`: bypasses the ANC HDR adapter, which
  segfaults in `libanc_hdr.so` during stock-camera capture on this
  platform. Capture works (passthrough); true ANC HDR processing is the
  only known deviation from stock.

## Fingerprint

EgisTech under-display sensor via `ets_fod_mmi_u` kernel module +
Trustonic TEE (`fingerprint-service-rbs`). HAL reports `ok`, UDFPS touch
path verified to sensor capture. Enrollment requires a real finger.

See `BUGFIX-LOG` history in the vendor/device commits for the full
bring-up record (39-5 → 39-25-8 vendor upgrade, FBE formatting
`make_f2fs -g android`, vendor AIDs, init import fixes).
