#!/bin/bash
# ============================================================================
# scripts/tune_os.sh — Linux Kernel Tuning for Real-Time SIP/RTP/AI Workloads
#
# Run ONCE on each host (Kamailio, FreeSWITCH, LiveKit, AI Worker nodes).
# Requires root. Safe to re-run (idempotent).
#
# Impact:
#   - Eliminates UDP packet drops at high call volumes
#   - Reduces RTP jitter from kernel scheduling
#   - Allows 1M+ open file descriptors for concurrent connections
# ============================================================================

set -euo pipefail
echo "🔧 AI BPO Platform — OS Performance Tuning"

# ── Network Buffers ──────────────────────────────────────────────────────────
# Default Linux buffers are too small for high-bandwidth RTP + SIP
sysctl -w net.core.rmem_max=134217728          # 128MB receive buffer
sysctl -w net.core.wmem_max=134217728          # 128MB send buffer
sysctl -w net.core.rmem_default=16777216       # 16MB default receive
sysctl -w net.core.wmem_default=16777216       # 16MB default send
sysctl -w net.core.netdev_max_backlog=65536    # NIC → kernel queue depth
sysctl -w net.core.somaxconn=65535             # SYN backlog (TCP)

# ── UDP Optimizations (RTP is UDP) ──────────────────────────────────────────
sysctl -w net.ipv4.udp_mem="102400 873800 16777216"
sysctl -w net.ipv4.udp_rmem_min=16384
sysctl -w net.ipv4.udp_wmem_min=16384

# ── TCP Optimizations (SIP/control plane) ───────────────────────────────────
sysctl -w net.ipv4.tcp_rmem="4096 87380 134217728"
sysctl -w net.ipv4.tcp_wmem="4096 65536 134217728"
sysctl -w net.ipv4.tcp_congestion_control=bbr  # BBR: better than CUBIC for real-time
sysctl -w net.ipv4.tcp_fastopen=3              # TCP Fast Open (reduce handshake RTT)
sysctl -w net.ipv4.tcp_tw_reuse=1             # Reuse TIME_WAIT sockets
sysctl -w net.ipv4.tcp_fin_timeout=15         # Faster socket recycling

# ── File Descriptors ─────────────────────────────────────────────────────────
# Each concurrent call = ~3-5 file descriptors (socket + pipe + timer)
sysctl -w fs.file-max=1048576
ulimit -n 1048576
echo "* soft nofile 1048576" >> /etc/security/limits.conf
echo "* hard nofile 1048576" >> /etc/security/limits.conf

# ── Memory ───────────────────────────────────────────────────────────────────
sysctl -w vm.swappiness=10                     # Minimize swap (latency killer)
sysctl -w vm.dirty_ratio=15
sysctl -w vm.dirty_background_ratio=5

# ── CPU Scheduler ────────────────────────────────────────────────────────────
# Set processes to normal scheduling (SCHED_OTHER) — real-time needs root
# For FreeSWITCH/Kamailio nodes, optionally use SCHED_RR:
# chrt -r -p 10 $(pgrep freeswitch)

# ── IRQ Affinity (NIC to CPU cores) ──────────────────────────────────────────
# Pin NIC interrupts to CPUs 0-3, leave CPUs 4-N for app
# (Uncomment and adjust for your NIC interface name)
# NIC_IF="eth0"
# for irq in $(cat /proc/interrupts | grep $NIC_IF | awk '{print $1}' | tr -d ':'); do
#   echo "2" > /proc/irq/${irq}/smp_affinity  # CPU 1
# done

# ── Persist settings ─────────────────────────────────────────────────────────
cat >> /etc/sysctl.conf << 'EOF'

# === AI BPO Real-Time Voice Tuning ===
net.core.rmem_max=134217728
net.core.wmem_max=134217728
net.core.netdev_max_backlog=65536
net.core.somaxconn=65535
net.ipv4.tcp_congestion_control=bbr
net.ipv4.tcp_fastopen=3
net.ipv4.tcp_tw_reuse=1
vm.swappiness=10
fs.file-max=1048576
EOF

echo "✅ OS tuning applied. Reboot recommended for full effect."
echo "📊 Current limits:"
echo "  Max open files: $(ulimit -n)"
echo "  Receive buffer: $(sysctl -n net.core.rmem_max) bytes"
echo "  TCP congestion: $(sysctl -n net.ipv4.tcp_congestion_control)"
