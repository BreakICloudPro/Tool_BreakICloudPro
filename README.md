<div align="center">

# ⚡ Tool_BreakICloudPro
### A12/A13 Passcode, Ramdisk & Activation Suite for Windows

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011%20x64-0078D4?style=flat-square&logo=windows&logoColor=white)](https://github.com/BreakICloud/Tool_BreakICloudPro)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PyQt5-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt5/)
[![Telegram](https://img.shields.io/badge/Telegram-@BreakICloud-2CA5E0?style=flat-square&logo=telegram&logoColor=white)](https://t.me/BreakICloud)

<br/>

<img src="icon.png" alt="Tool_BreakICloudPro" width="110" height="110" />

<br/>

Standalone Windows desktop tool for **Apple A12 & A13** devices. Supports Passcode backup/restore via SSH Ramdisk, auto-mounting, and AFC-based activation bypass without jailbreak.

</div>

---

## 📱 Supported Devices & iOS Compatibility

### ⚡ 1. A12+ ACTIVATION (Normal Mode)

The following devices and iOS firmware versions are fully supported by the activation server:

#### 📱 iPhone X / XR / XS Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone X** | `16.7.12` |
| **iPhone XR** | `18.7.1` · `18.7.2` · `26.1` |
| **iPhone XS** | `17.6.1` · `17.7` · `18.3` · `18.7.2` · `26.1` |
| **iPhone XS Max** | `17.4.1` · `18.4` · `18.7.1` · `18.7.2` · `26.1` |

#### 📱 iPhone 11 Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone 11** | `17.5` · `18.0.1` · `18.1` · `18.2.1` · `18.4.1` · `18.7.2` · `26.0.1` · `26.1` |
| **iPhone 11 Pro** | `17.5` · `18.5` · `18.7.2` · `26.0.1` · `26.1` |
| **iPhone 11 Pro Max** | `18.6` · `18.7.2` · `26.0.1` · `26.1` |

#### 📱 iPhone 12 Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone 12** | `18.6` · `18.7.2` · `26.1` |
| **iPhone 12 Pro** | `17.2` · `17.4.1` · `17.7` · `18.0.1` · `18.3` · `18.5` · `18.7.2` · `26.1` |
| **iPhone 12 Pro Max** | `18.1` · `18.4.1` · `18.6` · `18.7.2` · `26.0.1` · `26.1` |

#### 📱 iPhone 13 Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone 13** | `17.5.1` · `18.1` · `18.2` · `18.2.1` · `18.3` · `18.3.2` · `18.4.1` · `18.5` · `18.6` · `18.6.2` · `18.7.2` · `26.1` |
| **iPhone 13 Pro** | `18.3.2` · `18.7.2` · `26.1` |

#### 📱 iPhone 14 Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone 14** | `18.5` · `18.7.2` · `26.1` |
| **iPhone 14 Pro** | `17.4.1` · `18.2.1` · `18.7.2` · `26.1` |
| **iPhone 14 Pro Max** | `16.6` · `18.5` · `18.7.2` · `26.1` |

#### 📱 iPhone 15 / 16 Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone 15 Plus** | `18.5` · `18.7.2` · `26.1` |
| **iPhone 15 Pro Max** | `18.4` · `18.7.2` · `26.1` |
| **iPhone 16e** | `18.6.2` · `18.7.2` · `26.1` |

#### 📱 iPhone SE Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPhone SE (2nd Gen)** | `16.4.1` · `17.3.1` · `17.4.1` · `18.6.2` · `18.7.2` · `26.1` |
| **iPhone SE (3rd Gen)** | `18.4.1` · `18.5` · `18.6` · `18.7.2` · `26.1` |

#### 📟 iPad Series
| Device | Supported iOS Versions |
| :--- | :--- |
| **iPad 9th Gen (Cellular)** | `18.7.2` · `26.1` |
| **iPad 10th Gen (Wi-Fi)** | `17.6.1` · `18.7.2` · `26.1` |

> 🟢 **Activation Notes**:
> - **iOS 18.7.2** and **iOS 26.1** are universally supported across all listed A12+ models.
> - Multiple firmware branches across iOS 16.x, 17.x, 18.x, and 26.x are actively supported.

---

### 🔒 2. A12 / A13 PASSCODE SUITE (DFU Mode)
- **A12 Devices** (iPhone XR, XS, XS Max, iPad Mini 5, Air 3, iPad 8): **iOS 18.0 → 18.7.9**
- **A13 Devices** (iPhone 11, 11 Pro, 11 Pro Max, SE 2, iPad 9): **iOS 18.0 → iOS 27+ Beta**
- *Requires `PWND: usbliter8` via RP2350 board*.

### ⏳ 3. A12+ HELLO (No Change SN)
- Coming soon in upcoming updates.

---

## 🚀 How It Works

### ⚡ A12+ ACTIVATION
1. Connect device in normal mode.
2. Tool reads device info, captures `SystemGroup GUID` via live syslog, and pushes the activation database over AFC.
3. Automatically cleans cache, syncs metadata, and reboots device to complete setup.

### 🔒 PASSCODE (Step-by-Step)
1. **Enter DFU Mode**: Put your device into standard DFU Mode manually.
2. **Connect usbliter8**: Connect the device to your PC through the **usbliter8 (RP2350)** board to achieve pwned DFU state (`PWND: usbliter8`).
3. **🚀 BOOT (DFU)**: Auto-matches ramdisk zip, decrypts, uploads bootchain via `irecovery.exe`, starts `iproxy 2222→22`, connects SSH (`root/alpine`), and executes `mount_ich` to mount `/mnt2`.
4. **📤 BACKUP**: Pulls activation tickets & FairPlay tokens to `Backups/0x<ECID>_<TIMESTAMP>.zip`.
5. **📥 RESTORE**: Deploys saved tokens back to `/mnt2`, fixes permissions, and injects `SetupDone` into `com.apple.purplebuddy.plist` to boot straight to the Home Screen.

---

## 🛠️ Requirements & Build

- **OS**: Windows 10 / 11 (64-bit) with iTunes or 3uTools installed.
- **Hardware**: RP2350 board with `usbliter8` + USB-A to Lightning cable.

```bash
# Run from source
pip install -r requirements.txt
python break_icloud_pro.py

# Build single EXE
pyinstaller --noconfirm --clean --onefile --windowed --icon "icon.ico" --name "BreakICloudPro" --add-data "fonts;fonts/" --add-data "img;img/" --add-data "tools;tools/" --add-data "ramdisks;ramdisks/" --collect-all "colorama" --collect-all "art" --hidden-import "requests" --hidden-import "sqlite3" --hidden-import "paramiko" --hidden-import "scp" break_icloud_pro.py
```

---

## 🤝 Credits & Special Thanks

Big thanks and appreciation to the researchers and developers:

- ❤️ **Special THX to [BUNNY (@bunnyciaa)](https://github.com/bunnyciaa/)** — For passcode backup/restore methodology & skip-setup logic.
- ❤️ **Special THX to [aaronwaslost](https://github.com/aaronwaslost/A12-A13-All-Ramdisks-Usbliter8)** — For providing the A12/A13 Usbliter8 Ramdisk files.
- ⚡ **[@BreakICloud](https://t.me/BreakICloud)** — Windows standalone tool design, automated Ramdisk engine, and PyQt5 GUI.

---

## ⚖️ Disclaimer

For educational and personal device testing purposes only. Use responsibly.

---

## 💬 Contact

- **Telegram**: [@BreakICloud](https://t.me/BreakICloud)

---

## ☕ Buy Me a Coffee

If you'd like to support the project:
- **USDT (TRC20)**: `TMbC7E27CFzcFknum5SDrU3LYXKFFFeTRa`