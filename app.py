import streamlit as st
import streamlit.components.v1 as components
import json
import time

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Linux Boot Process Simulator",
    page_icon="🐧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Dark Linux Terminal Aesthetic
st.markdown("""
<style>
    /* Dark Theme Base Overrides */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Fira Code', 'Courier New', Courier, monospace;
    }
    
    /* Hide Streamlit Headers & Footers */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}

    /* Control Panel Buttons */
    .stButton>button {
        background-color: #21262d;
        color: #58a6ff;
        border: 1px solid #30363d;
        border-radius: 6px;
        font-family: 'Fira Code', monospace;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #30363d;
        color: #79c0ff;
        border-color: #8b949e;
        box-shadow: 0 0 10px rgba(88, 166, 255, 0.3);
    }
    
    /* Term Card Styles */
    .term-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 15px;
        margin-top: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
    }
    
    .term-title {
        color: #2f81f7;
        font-size: 1.1rem;
        font-weight: bold;
        border-bottom: 1px solid #30363d;
        padding-bottom: 5px;
        margin-bottom: 8px;
    }

    .term-desc {
        color: #8b949e;
        font-size: 0.9rem;
        line-height: 1.4;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# DATA DEFINITIONS: BOOT STAGES & KEYWORDS
# -----------------------------------------------------------------------------

BOOT_STAGES = [
    {
        "id": 0,
        "name": "POWER ON",
        "title": "Stage 1: System Power On & Firmware Trigger",
        "responsible": "Power Supply & CPU Hardware",
        "summary": "When powered on, electrical current energizes the system components and forces the CPU to execute instructions hardcoded in firmware.",
        "why": "CPUs cannot read operating system files directly from storage at startup; they require an initial hardware-driven startup routine.",
        "next_stage": "BIOS / UEFI Initialization",
        "keywords": ["CPU", "Firmware", "Power Supply", "Reset Vector"],
        "logs": [
            "[  0.000000] Power-On Signal detected on CPU motherboard bus.",
            "[  0.000001] Main Rail Voltages stabilized (12V, 5V, 3.3V).",
            "[  0.000002] CPU instruction pointer set to reset vector address 0xFFFFFFF0.",
            "[  0.000005] Jumping execution thread to system firmware ROM."
        ]
    },
    {
        "id": 1,
        "name": "BIOS / UEFI",
        "title": "Stage 2: Firmware Initialization & POST",
        "responsible": "System BIOS / UEFI Firmware",
        "summary": "The BIOS or UEFI initializes critical hardware components and executes the Power-On Self-Test (POST) to verify platform integrity.",
        "why": "Validates system hardware (RAM, Storage, CPU registers) prior to loading software to prevent unrecoverable crashes.",
        "next_stage": "Boot Device Selection",
        "keywords": ["BIOS", "UEFI", "POST", "Firmware", "NVRAM"],
        "logs": [
            "[  0.000120] Initializing UEFI Firmware v2.80 (American Megatrends).",
            "[  0.000250] Executing POST (Power-On Self-Test)...",
            "[  0.000510] POST: CPU Check OK (8 Cores detected).",
            "[  0.000840] POST: System Memory Check OK (16384MB DDR4 installed).",
            "[  0.001100] POST: Storage Controllers Online."
        ]
    },
    {
        "id": 2,
        "name": "BOOT DEVICE",
        "title": "Stage 3: Boot Device Selection",
        "responsible": "UEFI Boot Manager / BIOS Boot Selector",
        "summary": "Firmware scans configured non-volatile storage devices (NVMe SSD, HDD, USB) following the defined boot order to locate a bootable payload.",
        "why": "Determines which physical drive or network path holds the bootloader required to spin up the Linux OS.",
        "next_stage": "GRUB Bootloader Execution",
        "keywords": ["Boot Order", "NVMe SSD", "MBR", "GPT", "ESP"],
        "logs": [
            "[  0.001500] Scanning boot priority list...",
            "[  0.001720] Checking Boot Option #1: USB Mass Storage -> Not Found.",
            "[  0.002100] Checking Boot Option #2: NVMe SSD (PCIe Gen4 x4) -> Valid ESP found.",
            "[  0.002400] Located EFI System Partition (ESP) formatted as FAT32.",
            "[  0.002800] Executing boot payload: /EFI/BOOT/BOOTX64.EFI."
        ]
    },
    {
        "id": 3,
        "name": "GRUB",
        "title": "Stage 4: Bootloader (GRUB Execution)",
        "responsible": "GRUB 2 (Grand Unified Bootloader)",
        "summary": "GRUB presents the boot menu (if configured), loads the specified Linux Kernel image (`vmlinuz`) and `initramfs` into RAM, and passes system parameters.",
        "why": "The firmware cannot directly execute compressed OS kernels. GRUB bridges low-level hardware firmware with kernel loading.",
        "next_stage": "Linux Kernel Initialization",
        "keywords": ["GRUB", "Bootloader", "vmlinuz", "Kernel Parameters", "RAM"],
        "logs": [
            "[  0.003500] GRUB 2.06 loading kernel '/boot/vmlinuz-6.5.0-generic'...",
            "[  0.004200] Loading initial RAM disk '/boot/initrd.img-6.5.0-generic'...",
            "[  0.005100] Passing kernel command line parameters: root=UUID=5a2f... ro quiet splash.",
            "[  0.006000] Jumping execution pointer to Linux Kernel entry point."
        ]
    },
    {
        "id": 4,
        "name": "LINUX KERNEL",
        "title": "Stage 5: Linux Kernel Initialization",
        "responsible": "Linux OS Kernel (vmlinuz)",
        "summary": "The kernel uncompresses itself into RAM, configures virtual memory paging, probes CPU capabilities, initializes memory management, and sets up core drivers.",
        "why": "Establishes the fundamental operating environment, hardware abstraction layers, process scheduling, and memory protection.",
        "next_stage": "Initial RAM Filesystem (initramfs)",
        "keywords": ["Kernel", "vmlinuz", "Memory Management", "Drivers", "CPU", "Paging"],
        "logs": [
            "[  0.000000] Linux version 6.5.0-generic (buildd@lcy01-amd64-022) #35-Ubuntu SMP",
            "[  0.000000] Command line: BOOT_IMAGE=/boot/vmlinuz-6.5.0-generic root=UUID=e0... ro quiet",
            "[  0.004120] Memory: 16124MB available (1024K kernel code, 2048K reserved)",
            "[  0.012400] SMP: Allowing 8 CPUs, 8 hotplug CPUs",
            "[  0.035100] PCI: Probing PCI hardware buses... Done."
        ]
    },
    {
        "id": 5,
        "name": "INITRAMFS",
        "title": "Stage 6: Initial RAM Filesystem Execution",
        "responsible": "initramfs / initrd image",
        "summary": "Mounts a temporary root filesystem loaded entirely in RAM to execute necessary storage drivers (NVMe, RAID, LVM, Decryption) required to mount the real root disk.",
        "why": "Modern Linux systems use complex storage configurations. `initramfs` ensures storage drivers exist before the real root disk is accessible.",
        "next_stage": "systemd PID 1 Initialization",
        "keywords": ["initramfs", "Root Filesystem", "LUKS", "LVM", "Drivers", "pivot_root"],
        "logs": [
            "[  0.102100] Loading initramfs temporary filesystem in memory...",
            "[  0.115400] Executing /init script from early userspace RAM disk.",
            "[  0.142000] Loading block storage modules: nvme.ko, ext4.ko, dm_crypt.ko.",
            "[  0.180200] Unlocking encrypted root block device UUID=e08f-22a1...",
            "[  0.210000] Executing pivot_root: Switching temporary RAM root to real root SSD (/dev/nvme0n1p2)."
        ]
    },
    {
        "id": 6,
        "name": "SYSTEMD",
        "title": "Stage 7: Userspace Initialization (PID 1)",
        "responsible": "systemd / init daemon",
        "summary": "The kernel launches `systemd` as the first userspace process with Process ID 1 (PID 1). `systemd` parses dependency graphs and target files.",
        "why": "The kernel cannot manage user applications and services. PID 1 serves as the parent process for all background daemons and service routines.",
        "next_stage": "System Services Startup",
        "keywords": ["systemd", "PID 1", "Userspace", "Targets", "Unit Files"],
        "logs": [
            "[  0.250100] Executing /sbin/init -> symlinked to /lib/systemd/systemd.",
            "[  0.250500] systemd 252.4-1ubuntu1 running in system mode (+PAM +AUDIT +SELINUX +SYSTEMD_CGROUP).",
            "[  0.252000] Detected architecture x86-64.",
            "[  0.260000] Queueing default target: graphical.target.",
            "[  0.265000] Reached target Early Boot / System Initialization."
        ]
    },
    {
        "id": 7,
        "name": "SYSTEM SERVICES",
        "title": "Stage 8: Starting Parallel System Services",
        "responsible": "systemd Service Units",
        "summary": "systemd launches essential system daemons concurrently (Networking, D-Bus, Journald, NetworkManager, Display Manager) based on target definitions.",
        "why": "Brings up multi-user facilities, networking capabilities, audio layers, security policies, and graphical/text interfaces.",
        "next_stage": "User Login Prompt",
        "keywords": ["Services", "Networking", "D-Bus", "Display Manager", "Daemons"],
        "logs": [
            "[  0.310200] [ OK ] Started Journal Service (systemd-journald.service).",
            "[  0.342100] [ OK ] Started Network Manager (NetworkManager.service).",
            "[  0.380000] [ OK ] Started D-Bus System Message Bus.",
            "[  0.410500] [ OK ] Started OpenSSH Server Daemon (ssh.service).",
            "[  0.450000] [ OK ] Reached target Multi-User System Target."
        ]
    },
    {
        "id": 8,
        "name": "LOGIN PROMPT",
        "title": "Stage 9: User Authentication & Login Prompt",
        "responsible": "GDM / LightDM / getty",
        "summary": "The boot process completes by launching `getty` (text console) or a graphical Display Manager (GDM/LightDM), offering an authentication screen.",
        "why": "Protects system access and establishes isolated user user-space environments (shell sessions, graphical desktops).",
        "next_stage": "User Session Active (Boot Sequence Complete)",
        "keywords": ["Authentication", "Display Manager", "getty", "PAM", "User Session"],
        "logs": [
            "[  0.482000] [ OK ] Started GNOME Display Manager (gdm.service).",
            "[  0.500000] Reached target Graphical Interface / Boot Complete.",
            "",
            "Ubuntu 24.04 LTS linux-host tty1",
            "linux-host login: _"
        ]
    }
]

KEYWORD_DICT = {
    "CPU": {"term": "CPU (Central Processing Unit)", "definition": "The primary hardware component that executes machine code instructions. At power-on, its execution pointer jumps to the firmware reset vector address."},
    "Firmware": {"term": "Firmware", "definition": "Low-level software embedded in motherboard ROM hardware chips (BIOS or UEFI) that bootstraps hardware before OS loading."},
    "Power Supply": {"term": "Power Supply (PSU)", "definition": "Converts AC wall voltage to stable DC voltages (12V, 5V, 3.3V) and sends a 'Power-Good' signal to the motherboard to wake up the CPU."},
    "Reset Vector": {"term": "Reset Vector", "definition": "A fixed memory location where the CPU starts execution immediately upon receiving power. It points to the system firmware ROM."},
    "BIOS": {"term": "BIOS (Basic Input/Output System)", "definition": "Legacy firmware standard that performs hardware checks and loads bootloaders from the Master Boot Record (MBR) sector 0 of a disk."},
    "UEFI": {"term": "UEFI (Unified Extensible Firmware Interface)", "definition": "Modern replacement for BIOS. Supports GPT partition schemes, NVMe drives, secure boot, and can parse FAT32 filesystem structures directly."},
    "POST": {"term": "POST (Power-On Self-Test)", "definition": "Diagnostic sequence executed by firmware to verify that RAM, CPU registers, storage controllers, and peripherals operate correctly."},
    "NVRAM": {"term": "NVRAM (Non-Volatile RAM)", "definition": "Persistent firmware storage that preserves UEFI configuration settings, boot order lists, and EFI partition paths across reboots."},
    "Boot Order": {"term": "Boot Order / Priority", "definition": "A firmware configuration list dictating the sequence in which storage drives (NVMe, SATA SSD, USB) are probed for a valid bootloader."},
    "NVMe SSD": {"term": "NVMe / Storage Media", "definition": "High-speed solid-state storage connected via PCIe buses containing OS boot partitions, kernel images, and root filesystems."},
    "MBR": {"term": "MBR (Master Boot Record)", "definition": "Legacy 512-byte boot sector located at the start of a partitioned storage drive containing bootloader stage 1 machine code."},
    "GPT": {"term": "GPT (GUID Partition Table)", "definition": "Modern disk layout standard replacing MBR. Supports drive sizes larger than 2TB and contains dedicated EFI System Partitions (ESP)."},
    "ESP": {"term": "ESP (EFI System Partition)", "definition": "A FAT32-formatted disk partition containing EFI bootloader binaries (.efi) invoked directly by UEFI firmware."},
    "GRUB": {"term": "GRUB 2 Bootloader", "definition": "Grand Unified Bootloader. Software that provides a boot menu, parses filesystems, loads the compressed Linux kernel and initramfs into RAM, and jumps execution to the kernel."},
    "Bootloader": {"term": "Bootloader", "definition": "An intermediate program that bridges hardware firmware with an operating system kernel by loading OS payloads into system RAM."},
    "vmlinuz": {"term": "vmlinuz", "definition": "The executable file name of the compressed Linux kernel. It is self-extracting upon being loaded into virtual memory by GRUB."},
    "Kernel Parameters": {"term": "Kernel Parameters / Options", "definition": "Command-line flags passed by GRUB to the kernel (e.g., `root=UUID=... ro quiet splash`) controlling how the kernel initializes OS components."},
    "RAM": {"term": "RAM (System Memory)", "definition": "Volatile system memory where the Linux kernel, initramfs image, systemd processes, and runtime buffers reside during execution."},
    "Kernel": {"term": "Linux Operating System Kernel", "definition": "The core software component that manages hardware drivers, memory allocations, CPU scheduling, filesystems, and security boundaries."},
    "Memory Management": {"term": "Memory Management / Paging", "definition": "Kernel subsystem that configures virtual memory pages, physical memory tables, page fault handlers, and memory protection mechanisms."},
    "Drivers": {"term": "Device Drivers", "definition": "Kernel modules that act as software translators allowing Linux software to control physical hardware devices like GPUs, NICs, and NVMe controllers."},
    "Paging": {"term": "Virtual Memory Paging", "definition": "A memory management technique that isolates application address spaces using fixed-size blocks called memory pages managed by the CPU MMU."},
    "initramfs": {"term": "initramfs (Initial RAM Filesystem)", "definition": "A temporary cpio root filesystem image loaded into RAM. It contains drivers and scripts needed to locate, decrypt, and mount the real root partition."},
    "Root Filesystem": {"term": "Root Filesystem (/)", "definition": "The primary persistent disk directory structure containing system binaries (/bin), libraries (/lib), configuration files (/etc), and user data."},
    "LUKS": {"term": "LUKS Disk Encryption", "definition": "Linux Unified Key Setup. Encryption layer applied to disk partitions requiring passwords or keys to unlock during early initramfs boot."},
    "LVM": {"term": "LVM (Logical Volume Manager)", "definition": "Storage management abstraction layer allowing dynamic resizing and aggregation of multiple physical hard drives into logical volumes."},
    "pivot_root": {"term": "pivot_root System Call", "definition": "A system command executed inside initramfs that swaps the temporary memory root directory with the newly mounted real storage root directory."},
    "systemd": {"term": "systemd Init System", "definition": "The software suite and init system that launches as PID 1, managing parallel service execution, socket activation, device events, and user targets."},
    "PID 1": {"term": "PID 1 (Process ID 1)", "definition": "The first user-space process created by the Linux kernel. It serves as the ultimate parent process for all running services and user programs."},
    "Userspace": {"term": "Userspace / User Mode", "definition": "Privilege ring where normal software applications run without direct hardware access, isolated from the protected kernel space (Ring 0)."},
    "Targets": {"term": "systemd Targets", "definition": "Logical grouping files (.target) used by systemd to bring the system to specific operating states (e.g., multi-user.target, graphical.target)."},
    "Unit Files": {"term": "systemd Unit Files", "definition": "Configuration text files (.service, .mount, .target) that define how systemd launches, monitors, and stops services and resources."},
    "Services": {"term": "System Services / Daemons", "definition": "Background utility processes (e.g., SSH, NetworkManager, Cron) managed by systemd that perform continuous operating system roles."},
    "Networking": {"term": "Network Stack Daemon", "definition": "Services (NetworkManager, systemd-networkd) that initialize network interface cards, request IP addresses via DHCP, and configure routing tables."},
    "D-Bus": {"term": "D-Bus Message Bus", "definition": "An Inter-Process Communication (IPC) system allowing Linux services and desktop apps to communicate messages and events asynchronously."},
    "Display Manager": {"term": "Display Manager (GDM/LightDM)", "definition": "Graphical login screen manager that initializes the graphical server (X11/Wayland) and authenticates user desktop sessions."},
    "Daemons": {"term": "Daemons", "definition": "Non-interactive background processes running continuously on Linux systems to handle hardware events, timers, or network traffic."},
    "Authentication": {"term": "PAM / User Authentication", "definition": "Pluggable Authentication Modules framework that verifies user passwords or keys before creating a desktop/shell session."},
    "getty": {"term": "getty / tty Console", "definition": "A terminal process that manages physical or virtual text-based terminal consoles (tty1-tty6) and prompts users for command-line login credentials."}
}

QUIZ_QUESTIONS = [
    {
        "question": "Which software component executes FIRST immediately upon receiving motherboard electrical power?",
        "options": ["GRUB Bootloader", "System BIOS / UEFI Firmware", "Linux Kernel", "systemd PID 1"],
        "answer": "System BIOS / UEFI Firmware",
        "explanation": "At power-on, the CPU instruction pointer jumps to the hardware reset vector where firmware (BIOS/UEFI) resides."
    },
    {
        "question": "What is the primary role of the GRUB bootloader in the Linux boot sequence?",
        "options": [
            "Perform hardware diagnostic checks (POST)",
            "Mount encrypted storage drives",
            "Load the compressed Linux kernel and initramfs into RAM",
            "Start background network services"
        ],
        "answer": "Load the compressed Linux kernel and initramfs into RAM",
        "explanation": "GRUB bridges firmware with the OS by locating kernel files on disk, loading them into memory, and executing them."
    },
    {
        "question": "Why is an 'initramfs' (Initial RAM Filesystem) required on modern Linux installations?",
        "options": [
            "To display a graphical desktop animation during boot",
            "To provide temporary storage drivers/tools needed to locate and mount the real root partition",
            "To replace systemd as Process ID 1",
            "To check CPU clock speeds and fan controllers"
        ],
        "answer": "To provide temporary storage drivers/tools needed to locate and mount the real root partition",
        "explanation": "initramfs lives in RAM and contains block storage, decryption, and LVM drivers required before the real root disk can be accessed."
    },
    {
        "question": "What process receiving PID 1 is initialized by the Linux kernel to start user-space services on modern distributions?",
        "options": ["vmlinuz", "getty", "systemd", "BIOS"],
        "answer": "systemd",
        "explanation": "The kernel launches systemd as Process ID 1 (PID 1) in user space, which then brings up services concurrently."
    }
]

# -----------------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------

if 'current_stage' not in st.session_state:
    st.session_state.current_stage = 0
if 'is_playing' not in st.session_state:
    st.session_state.is_playing = False
if 'selected_keyword' not in st.session_state:
    st.session_state.selected_keyword = None
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = "Boot Simulation"
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False

# Auto-Advance logic for auto-play simulation mode
if st.session_state.is_playing:
    time.sleep(2.5)  # Pace between animation steps
    if st.session_state.current_stage < len(BOOT_STAGES) - 1:
        st.session_state.current_stage += 1
        st.rerun()
    else:
        st.session_state.is_playing = False
        st.rerun()

# -----------------------------------------------------------------------------
# HEADER & APP TOP BAR
# -----------------------------------------------------------------------------

st.markdown("""
<div style="text-align: center; margin-bottom: 20px; border-bottom: 1px solid #30363d; padding-bottom: 15px;">
    <h1 style="color: #58a6ff; font-family: 'Fira Code', monospace; margin-bottom: 5px;">
        🐧 Linux Boot Process Simulator
    </h1>
    <p style="color: #8b949e; font-size: 1rem; margin-top: 0;">
        Interactive Visualization & System Architecture Demonstrator | CS Academic Assignment
    </p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# NAVIGATION CONTROL PANEL (Buttons & Timeline Selector)
# -----------------------------------------------------------------------------

ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4, ctrl_col5 = st.columns([1.2, 1.2, 1.2, 1.2, 3])

with ctrl_col1:
    if st.button("⏮ PREVIOUS", use_container_width=True):
        st.session_state.is_playing = False
        if st.session_state.current_stage > 0:
            st.session_state.current_stage -= 1
            st.rerun()

with ctrl_col2:
    if st.button("NEXT ⏭", use_container_width=True):
        st.session_state.is_playing = False
        if st.session_state.current_stage < len(BOOT_STAGES) - 1:
            st.session_state.current_stage += 1
            st.rerun()

with ctrl_col3:
    if not st.session_state.is_playing:
        if st.button("▶ AUTO PLAY", use_container_width=True):
            st.session_state.is_playing = True
            st.rerun()
    else:
        if st.button("⏸ PAUSE", use_container_width=True):
            st.session_state.is_playing = False
            st.rerun()

with ctrl_col4:
    if st.button("🔄 RESTART", use_container_width=True):
        st.session_state.is_playing = False
        st.session_state.current_stage = 0
        st.session_state.selected_keyword = None
        st.rerun()

with ctrl_col5:
    stage_names = [f"{s['id']+1}. {s['name']}" for s in BOOT_STAGES]
    selected_stage_str = st.selectbox(
        "Jump Directly to Stage:",
        stage_names,
        index=st.session_state.current_stage,
        label_visibility="collapsed"
    )
    new_stage_id = int(selected_stage_str.split(".")[0]) - 1
    if new_stage_id != st.session_state.current_stage:
        st.session_state.is_playing = False
        st.session_state.current_stage = new_stage_id
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# HTML/JS/SVG INTERACTIVE BLOCK DIAGRAM & ANIMATION COMPONENT
# -----------------------------------------------------------------------------

current_stage_data = BOOT_STAGES[st.session_state.current_stage]

def generate_interactive_diagram_html(current_stage_idx):
    """
    Generates a full interactive HTML/SVG component rendered directly inside
    Streamlit via components.v1.html(). Contains animated flows, clickable blocks,
    and stage-specific dynamic visual animations.
    """
    stages_json = json.dumps([s["name"] for s in BOOT_STAGES])
    
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                font-family: 'Fira Code', Consolas, monospace;
            }}
            body {{
                background-color: #0d1117;
                color: #c9d1d9;
                padding: 10px;
                overflow: hidden;
            }}
            
            /* Diagram Layout */
            .diagram-container {{
                display: flex;
                flex-direction: row;
                align-items: center;
                justify-content: space-between;
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 8px;
                padding: 12px 10px;
                margin-bottom: 15px;
                position: relative;
            }}

            .diagram-block {{
                flex: 1;
                text-align: center;
                padding: 10px 4px;
                margin: 0 3px;
                background-color: #21262d;
                border: 2px solid #30363d;
                border-radius: 6px;
                color: #8b949e;
                font-size: 0.72rem;
                font-weight: bold;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                user-select: none;
            }}

            .diagram-block:hover {{
                border-color: #58a6ff;
                color: #58a6ff;
            }}

            /* Stage States */
            .diagram-block.active {{
                background-color: #1f6feb;
                border-color: #58a6ff;
                color: #ffffff;
                box-shadow: 0 0 14px rgba(88, 166, 255, 0.6);
                transform: translateY(-2px);
            }}

            .diagram-block.completed {{
                background-color: #112d23;
                border-color: #238636;
                color: #7ee787;
            }}

            .diagram-arrow {{
                color: #30363d;
                font-size: 0.9rem;
                font-weight: bold;
            }}
            .diagram-arrow.active {{
                color: #58a6ff;
                text-shadow: 0 0 8px #58a6ff;
            }}

            /* Stage Visual Stage Canvas */
            .stage-canvas {{
                background-color: #010409;
                border: 1px solid #30363d;
                border-radius: 8px;
                height: 240px;
                position: relative;
                display: flex;
                align-items: center;
                justify-content: center;
                overflow: hidden;
            }}

            /* Animations and Stage Specific Visuals */
            .power-button {{
                width: 70px;
                height: 70px;
                border-radius: 50%;
                border: 4px solid #30363d;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 28px;
                color: #30363d;
                transition: all 0.5s;
            }}
            .power-button.active {{
                border-color: #7ee787;
                color: #7ee787;
                box-shadow: 0 0 25px rgba(126, 231, 135, 0.8);
            }}

            .pulse-ring {{
                position: absolute;
                width: 100px;
                height: 100px;
                border: 2px solid #58a6ff;
                border-radius: 50%;
                animation: pulse 1.5s infinite;
            }}

            @keyframes pulse {{
                0% {{ transform: scale(0.6); opacity: 1; }}
                100% {{ transform: scale(1.6); opacity: 0; }}
            }}

            /* Grid Layout for Hardware Check Stage */
            .hw-grid {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 15px;
                width: 80%;
            }}
            .hw-card {{
                background: #161b22;
                border: 1px solid #30363d;
                padding: 12px;
                border-radius: 6px;
                text-align: center;
                font-size: 0.85rem;
            }}
            .hw-card.pass {{
                border-color: #238636;
                color: #7ee787;
                background: #0d281e;
            }}

            /* Data Flow Stream Animation */
            .flow-box {{
                display: flex;
                align-items: center;
                gap: 20px;
            }}
            .node {{
                padding: 15px 25px;
                background: #161b22;
                border: 2px solid #58a6ff;
                border-radius: 8px;
                color: #58a6ff;
                font-weight: bold;
            }}
            .data-packet {{
                width: 16px;
                height: 16px;
                background-color: #7ee787;
                border-radius: 50%;
                box-shadow: 0 0 10px #7ee787;
                animation: travel 1.8s infinite linear;
            }}
            @keyframes travel {{
                0% {{ transform: translateX(-60px); opacity: 0; }}
                50% {{ opacity: 1; }}
                100% {{ transform: translateX(60px); opacity: 0; }}
            }}

            /* Service List Animation */
            .service-list {{
                width: 75%;
                display: flex;
                flex-direction: column;
                gap: 8px;
            }}
            .service-item {{
                background: #161b22;
                border: 1px solid #30363d;
                padding: 6px 12px;
                border-radius: 4px;
                font-size: 0.8rem;
                display: flex;
                justify-content: space-between;
                opacity: 0;
                animation: fadeIn 0.4s forwards;
            }}
            @keyframes fadeIn {{
                to {{ opacity: 1; }}
            }}

            /* Terminal Prompt Styling */
            .terminal-window {{
                width: 80%;
                background: #000000;
                border: 1px solid #30363d;
                border-radius: 6px;
                padding: 15px;
                font-family: 'Fira Code', monospace;
                color: #7ee787;
                box-shadow: 0 0 15px rgba(0,0,0,0.8);
            }}
            .cursor {{
                display: inline-block;
                width: 8px;
                height: 15px;
                background: #7ee787;
                margin-left: 5px;
                animation: blink 0.8s infinite;
            }}
            @keyframes blink {{
                50% {{ opacity: 0; }}
            }}
        </style>
    </head>
    <body>

        <!-- CENTRAL PROCESS BLOCK DIAGRAM -->
        <div class="diagram-container">
            <script>
                const stages = {stages_json};
                const currentIdx = {current_stage_idx};
                
                stages.forEach((name, idx) => {{
                    let className = "diagram-block";
                    if (idx === currentIdx) className += " active";
                    else if (idx < currentIdx) className += " completed";
                    
                    document.write(`<div class="${{className}}">${{idx+1}}. ${{name}}</div>`);
                    if (idx < stages.length - 1) {{
                        let arrowClass = idx < currentIdx ? "diagram-arrow active" : "diagram-arrow";
                        document.write(`<div class="${{arrowClass}}">➔</div>`);
                    }}
                }});
            </script>
        </div>

        <!-- DYNAMIC ANIMATION DISPLAY CANVAS -->
        <div class="stage-canvas">
            <script>
                const idx = {current_stage_idx};

                if (idx === 0) {{
                    // POWER ON VISUALIZATION
                    document.write(`
                        <div style="display:flex; flex-direction:column; align-items:center; gap:12px;">
                            <div class="pulse-ring"></div>
                            <div class="power-button active">⏻</div>
                            <div style="color:#7ee787; font-weight:bold; font-size:0.9rem;">
                                ELECTRICAL POWER STABILIZED ➔ CPU RESET VECTOR ACTIVATED
                            </div>
                        </div>
                    `);
                }} else if (idx === 1) {{
                    // BIOS / UEFI POST VISUALIZATION
                    document.write(`
                        <div class="hw-grid">
                            <div class="hw-card pass">CPU: OK<br><small>8 Cores Active</small></div>
                            <div class="hw-card pass">RAM: OK<br><small>16GB DDR4 Pass</small></div>
                            <div class="hw-card pass">NVMe SSD: OK<br><small>PCIe Bus Ready</small></div>
                            <div class="hw-card pass">FIRMWARE: OK<br><small>UEFI v2.80</small></div>
                        </div>
                    `);
                }} else if (idx === 2) {{
                    // BOOT DEVICE SELECTION
                    document.write(`
                        <div class="flow-box">
                            <div class="node" style="border-color:#8b949e; color:#8b949e;">UEFI NVRAM</div>
                            <div class="data-packet"></div>
                            <div class="node" style="border-color:#238636; color:#7ee787;">NVMe SSD (Bootable ESP)</div>
                        </div>
                    `);
                }} else if (idx === 3) {{
                    // GRUB BOOTLOADER VISUALIZATION
                    document.write(`
                        <div style="width:70%; background:#161b22; border:1px solid #58a6ff; border-radius:6px; padding:15px;">
                            <div style="color:#58a6ff; font-weight:bold; margin-bottom:8px; border-bottom:1px solid #30363d; padding-bottom:4px;">
                                GNU GRUB version 2.06
                            </div>
                            <div style="background:#1f6feb; color:#fff; padding:4px 8px; border-radius:3px; font-size:0.8rem;">
                                * Ubuntu Linux (Kernel v6.5.0-generic)
                            </div>
                            <div style="color:#8b949e; padding:4px 8px; font-size:0.8rem;">
                                Advanced options for Ubuntu Linux
                            </div>
                            <div style="margin-top:12px; color:#7ee787; font-size:0.75rem;">
                                Loading kernel & initramfs into System RAM...
                            </div>
                        </div>
                    `);
                }} else if (idx === 4) {{
                    // KERNEL INITIALIZATION
                    document.write(`
                        <div class="flow-box">
                            <div class="node" style="border-color:#d29922; color:#d29922;">GRUB</div>
                            <div style="display:flex; flex-direction:column; align-items:center;">
                                <span style="font-size:0.7rem; color:#8b949e;">Transferring Control</span>
                                <div class="data-packet" style="background:#d29922; box-shadow:0 0 10px #d29922;"></div>
                            </div>
                            <div class="node" style="border-color:#a371f7; color:#d2a8ff;">Linux Kernel (RAM)</div>
                        </div>
                    `);
                }} else if (idx === 5) {{
                    // INITRAMFS VISUALIZATION
                    document.write(`
                        <div style="text-align:center;">
                            <div style="padding:10px 20px; background:#261c14; border:1px solid #f0883e; border-radius:6px; color:#f0883e; font-weight:bold; margin-bottom:10px;">
                                Temporary RAM Root (initramfs)
                            </div>
                            <div style="color:#8b949e; font-size:0.8rem;">
                                ↓ Loading storage & decryption modules → Mounting real root SSD (`/dev/nvme0n1p2`)
                            </div>
                        </div>
                    `);
                }} else if (idx === 6) {{
                    // SYSTEMD PID 1
                    document.write(`
                        <div style="text-align:center;">
                            <div class="node" style="border-color:#58a6ff; color:#58a6ff; font-size:1.1rem; padding:12px 30px;">
                                systemd (PID 1)
                            </div>
                            <div style="color:#7ee787; font-size:0.8rem; margin-top:10px;">
                                Parsing /etc/systemd/system target dependencies...
                            </div>
                        </div>
                    `);
                }} else if (idx === 7) {{
                    // SYSTEM SERVICES VISUALIZATION
                    document.write(`
                        <div class="service-list">
                            <div class="service-item" style="animation-delay: 0.1s;">
                                <span>[ OK ] Started Journal Service (systemd-journald)</span>
                                <span style="color:#7ee787;">ACTIVE</span>
                            </div>
                            <div class="service-item" style="animation-delay: 0.3s;">
                                <span>[ OK ] Started Network Manager (NetworkManager.service)</span>
                                <span style="color:#7ee787;">ACTIVE</span>
                            </div>
                            <div class="service-item" style="animation-delay: 0.5s;">
                                <span>[ OK ] Started OpenSSH Daemon (sshd.service)</span>
                                <span style="color:#7ee787;">ACTIVE</span>
                            </div>
                            <div class="service-item" style="animation-delay: 0.7s;">
                                <span>[ OK ] Reached target Graphical Interface</span>
                                <span style="color:#7ee787;">READY</span>
                            </div>
                        </div>
                    `);
                }} else if (idx === 8) {{
                    // LOGIN PROMPT VISUALIZATION
                    document.write(`
                        <div class="terminal-window">
                            <div>Ubuntu 24.04 LTS linux-host tty1</div>
                            <br>
                            <div>linux-host login: <span style="color:#ffffff;">student</span></div>
                            <div>Password: <span style="color:#ffffff;">••••••••••••</span></div>
                            <br>
                            <div style="color:#7ee787;">Welcome to Linux 6.5.0-generic x86_64!</div>
                            <div>student@linux-host:~$ <span class="cursor"></span></div>
                        </div>
                    `);
                }}
            </script>
        </div>

    </body>
    </html>
    """
    return html_code

# Render Interactive Visualization SVG/JS Canvas Component
components.html(generate_interactive_diagram_html(st.session_state.current_stage), height=340)

# -----------------------------------------------------------------------------
# MAIN EXPLANATION & EDUCATIONAL TABS
# -----------------------------------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Stage Breakdown",
    "🖥 System Architecture",
    "📜 Boot Log Console",
    "🧪 Knowledge Quiz"
])

# -----------------------------------------------------------------------------
# TAB 1: STAGE BREAKDOWN & KEYWORD EXPLANATIONS
# -----------------------------------------------------------------------------

with tab1:
    col_exp1, col_exp2 = st.columns([3, 2])
    
    with col_exp1:
        st.markdown(f"### {current_stage_data['title']}")
        
        # Educational Structured Grid
        st.markdown(f"""
        <div style="background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 18px; margin-bottom: 15px;">
            <p style="margin-bottom: 10px;"><strong>⚙️ Responsible Component:</strong> <span style="color: #58a6ff;">{current_stage_data['responsible']}</span></p>
            <p style="margin-bottom: 10px;"><strong>📝 What Happens?</strong><br><span style="color: #c9d1d9;">{current_stage_data['summary']}</span></p>
            <p style="margin-bottom: 10px;"><strong>💡 Why Does It Happen?</strong><br><span style="color: #8b949e;">{current_stage_data['why']}</span></p>
            <p style="margin-bottom: 0;"><strong>➔ Next Phase:</strong> <span style="color: #7ee787;">{current_stage_data['next_stage']}</span></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Interactive Keywords Section
        st.markdown("#### 🏷️ Interactive Concept Keywords (Click to Inspect):")
        kw_cols = st.columns(len(current_stage_data['keywords']))
        for i, kw in enumerate(current_stage_data['keywords']):
            with kw_cols[i]:
                if st.button(f"[{kw}]", key=f"kw_btn_{i}_{kw}"):
                    st.session_state.selected_keyword = kw

    with col_exp2:
        st.markdown("### 📚 Keyword Inspector")
        if st.session_state.selected_keyword and st.session_state.selected_keyword in KEYWORD_DICT:
            kw_info = KEYWORD_DICT[st.session_state.selected_keyword]
            st.markdown(f"""
            <div class="term-card">
                <div class="term-title">📌 {kw_info['term']}</div>
                <div class="term-desc">{kw_info['definition']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Click any keyword on the left to display its full technical definition and underlying concept.")

# -----------------------------------------------------------------------------
# TAB 2: SYSTEM ARCHITECTURE ("INSIDE THE COMPUTER")
# -----------------------------------------------------------------------------

with tab2:
    st.markdown("### 🖥 Inside the Hardware & OS Control Layers")
    st.caption("Visualizing where data and execution control reside during this stage.")
    
    arch_col1, arch_col2, arch_col3, arch_col4 = st.columns(4)
    
    stage = st.session_state.current_stage
    
    with arch_col1:
        cpu_state = "EXECUTION ACTIVE" if stage in [0, 1, 4, 6] else "IDLE / IDT"
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; padding:15px; border-radius:8px; text-align:center;">
            <h4 style="color:#58a6ff;">🔲 CPU</h4>
            <p style="font-size:0.8rem; color:#8b949e;">Status: <br><strong style="color:#7ee787;">{cpu_state}</strong></p>
        </div>
        """, unsafe_allow_html=True)

    with arch_col2:
        ram_state = "Empty" if stage == 0 else ("Firmware Vectors" if stage == 1 else "Kernel & initramfs Loaded")
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; padding:15px; border-radius:8px; text-align:center;">
            <h4 style="color:#a371f7;">🧠 RAM (Memory)</h4>
            <p style="font-size:0.8rem; color:#8b949e;">Resident Data: <br><strong style="color:#d2a8ff;">{ram_state}</strong></p>
        </div>
        """, unsafe_allow_html=True)

    with arch_col3:
        ssd_state = "Active Reading" if stage in [2, 3, 5] else "Standby"
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; padding:15px; border-radius:8px; text-align:center;">
            <h4 style="color:#f0883e;">💾 NVMe Storage</h4>
            <p style="font-size:0.8rem; color:#8b949e;">Bus Traffic: <br><strong style="color:#ffa657;">{ssd_state}</strong></p>
        </div>
        """, unsafe_allow_html=True)

    with arch_col4:
        firm_state = "Relinquished Control" if stage >= 4 else "Hardware Master"
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; padding:15px; border-radius:8px; text-align:center;">
            <h4 style="color:#79c0ff;">⚡ Firmware ROM</h4>
            <p style="font-size:0.8rem; color:#8b949e;">Control Mode: <br><strong style="color:#79c0ff;">{firm_state}</strong></p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    #### Architectural Control Flow Rule
    1. **Firmware Domain (Stages 1-3):** Hardware-bound, executes from ROM, searches disk drives.
    2. **Kernel Domain (Stages 4-5):** Decompresses into RAM, initializes memory paging and CPU scheduling.
    3. **Userspace Domain (Stages 6-9):** Starts systemd (PID 1), enforces privilege isolation, launches services and GUI/Terminal prompts.
    """)

# -----------------------------------------------------------------------------
# TAB 3: LIVE BOOT LOG CONSOLE
# -----------------------------------------------------------------------------

with tab3:
    st.markdown("### 📜 Simulated Linux dmesg / Boot Console Output")
    
    # Cumulative Boot Log Generator
    accumulated_logs = []
    for s_idx in range(st.session_state.current_stage + 1):
        accumulated_logs.extend(BOOT_STAGES[s_idx]["logs"])
    
    log_text = "\n".join(accumulated_logs)
    
    st.text_area(
        label="Terminal Console Buffer:",
        value=log_text,
        height=280,
        disabled=True
    )

# -----------------------------------------------------------------------------
# TAB 4: KNOWLEDGE EVALUATION QUIZ
# -----------------------------------------------------------------------------

with tab4:
    st.markdown("### 🧪 Test Your Knowledge: Linux Boot Process")
    
    score = 0
    for q_idx, q in enumerate(QUIZ_QUESTIONS):
        st.markdown(f"**Q{q_idx+1}: {q['question']}**")
        user_choice = st.radio(
            f"Select answer for Q{q_idx+1}:",
            q['options'],
            key=f"quiz_q_{q_idx}",
            index=None
        )
        if user_choice:
            st.session_state.quiz_answers[q_idx] = user_choice
            
        if st.session_state.quiz_submitted:
            correct_ans = q['answer']
            chosen_ans = st.session_state.quiz_answers.get(q_idx, None)
            if chosen_ans == correct_ans:
                st.success(f"✓ Correct! {q['explanation']}")
                score += 1
            else:
                st.error(f"✗ Incorrect. Correct answer: **{correct_ans}**. {q['explanation']}")
        st.markdown("---")

    if st.button("Submit Quiz Answers"):
        st.session_state.quiz_submitted = True
        st.rerun()

    if st.session_state.quiz_submitted:
        st.markdown(f"### 🏆 Final Score: `{score} / {len(QUIZ_QUESTIONS)}`")

# -----------------------------------------------------------------------------
# FOOTER & ACADEMIC CREDITS
# -----------------------------------------------------------------------------

st.markdown("""
<div style="text-align: center; color: #8b949e; font-size: 0.8rem; margin-top: 30px; border-top: 1px solid #30363d; padding-top: 15px;">
    Linux Boot Process Interactive Educational Web Application | Built with Python, Streamlit & Web Component Standards
</div>
""", unsafe_allow_html=True)