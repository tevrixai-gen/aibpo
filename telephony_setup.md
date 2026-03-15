# Telephony Setup

## Linking Twilio SIP Trunking to Video SDK Inbound Gateway

1. **Create a Twilio SIP Trunk**:
   - Log in to your Twilio Console.
   - Navigate to the "SIP Trunking" section and create a new SIP Trunk.
   - Configure the SIP Trunk with the required settings (e.g., authentication, allowed IPs).

2. **Configure the Video SDK Inbound Gateway**:
   - Obtain the SIP URI for the Video SDK Inbound Gateway.
   - Add this SIP URI as the termination point in your Twilio SIP Trunk settings.

3. **Test the Connection**:
   - Use a SIP client to make a test call to the Twilio SIP Trunk.
   - Verify that the call is routed to the Video SDK Inbound Gateway.

4. **Troubleshooting**:
   - Check Twilio logs for any errors.
   - Ensure that the Video SDK Inbound Gateway is correctly configured to handle inbound calls.