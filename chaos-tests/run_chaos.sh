#!/bin/bash
# -------------------------------------------------------------
# FAANG CHAOS TESTING SCRIPT: SIP BOMBING + POD DESTRUCTION
# -------------------------------------------------------------

echo "🔥 INITIATING CHAOS PROTOCOL 🔥"
echo "Targeting Voice Infrastructure..."

TARGET_IP=${1:-127.0.0.1}
TARGET_PORT=${2:-5060}

# 1. Start the massive load generator
echo "🚀 1. Launching SIPp Load Generator (10,000 Calls at 500 Calls/Sec)..."
# -r 500 : 500 calls per second
# -m 10000 : max 10000 calls total
# -nd : no default replies
# -bg : run in background
sipp $TARGET_IP:$TARGET_PORT -sf sipp-scenario.xml -r 500 -m 10000 -nd -trace_err -bg

echo "⌛ Waiting 5 seconds for traffic to saturate the Edge Nodes..."
sleep 5

# 2. Inject Random Failures
echo "💀 2. Injecting Node Failures (Killing random Rust Engine Pods under max load)..."
for i in {1..3}; do
  # Find a random pod in the voice-engine deployment
  POD_NAME=$(kubectl get pods -n voice-system -l app=voice-engine -o jsonpath='{.items[*].metadata.name}' | awk '{print $1}')
  
  if [ ! -z "$POD_NAME" ]; then
    echo "   💥 Terminating active pod: $POD_NAME"
    # Kill it violently without grace period
    kubectl delete pod $POD_NAME -n voice-system --grace-period=0 --force > /dev/null 2>&1 &
  else
    echo "   ⚠️ No pods found to kill. Are they running?"
  fi
  sleep 3
done

# 3. Watch the System Heal Itself
echo "📈 3. Monitoring Kubernetes Horizontal Pod Autoscaler (HPA)..."
echo "Watch the CPU metrics spike, and new nodes spin up to handle the load."
echo "(Press Ctrl+C to exit monitor)"
echo "-------------------------------------------------------------"

kubectl get hpa -n voice-system -w
