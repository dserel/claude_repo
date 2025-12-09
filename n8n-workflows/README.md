# WhatsApp to Trello Integration - n8n Workflow

This n8n workflow automatically creates a Trello card for every WhatsApp message received through the WhatsApp Business API.

## Prerequisites

Before setting up this workflow, you'll need:

1. **n8n instance** - Self-hosted or cloud version (https://n8n.io)
2. **WhatsApp Business API** access - Through Meta/Facebook Business
3. **Trello account** with API access
4. A Trello board and list where cards will be created

## Features

- ✅ Automatically creates Trello cards from WhatsApp messages
- ✅ Captures sender information (name, phone number)
- ✅ Includes message content in card description
- ✅ Timestamps for tracking when messages were received
- ✅ Supports text messages from WhatsApp

## Setup Instructions

### Step 1: Import Workflow to n8n

1. Open your n8n instance
2. Click on **Workflows** in the left sidebar
3. Click **Import from File** or **Import from URL**
4. Select the `whatsapp-to-trello.json` file
5. The workflow will be imported with 2 nodes:
   - WhatsApp Trigger (Webhook)
   - Create Trello Card

### Step 2: Configure Trello Credentials

1. Click on the **Create Trello Card** node
2. Click **Create New Credential** for Trello
3. You'll need to authenticate with Trello:
   - Option A: Use OAuth2 (recommended)
   - Option B: Use API Key and Token

   **To get Trello API credentials:**
   - Go to https://trello.com/power-ups/admin
   - Create a new Power-Up or use existing
   - Get your API Key
   - Generate a Token with read/write permissions

4. Save the credentials

### Step 3: Configure Trello Board and List

1. In the **Create Trello Card** node:
   - Select your **Board** from the dropdown
   - Select the **List** where cards should be created
2. Customize the card template if needed:
   - **Card Name**: By default shows sender number and timestamp
   - **Description**: Contains full message details
3. Save the node configuration

### Step 4: Set Up WhatsApp Webhook

1. Click on the **WhatsApp Trigger** node
2. Copy the **Webhook URL** (it will look like: `https://your-n8n-instance.com/webhook/whatsapp-webhook`)
3. Keep this URL for the next step

### Step 5: Configure WhatsApp Business API

1. Go to your **Meta for Developers** dashboard (https://developers.facebook.com)
2. Select your WhatsApp Business app
3. Navigate to **WhatsApp > Configuration**
4. In the **Webhook** section:
   - Click **Edit** or **Configure Webhooks**
   - Paste your n8n webhook URL
   - Set a **Verify Token** (you can use any string, e.g., "my_verify_token")
   - Subscribe to **messages** webhook field
5. Save the webhook configuration

### Step 6: Update n8n Webhook (if using verify token)

If WhatsApp requires webhook verification:

1. Go back to the **WhatsApp Trigger** node in n8n
2. Under **Options**, add:
   - **Webhook Verification**: Enable if needed
3. You may need to use a custom webhook node to handle GET verification requests

### Step 7: Activate the Workflow

1. Click the **Active** toggle in the top-right corner of the workflow
2. The workflow is now live and listening for WhatsApp messages

## Testing

### Test the Workflow

1. Send a WhatsApp message to your WhatsApp Business number
2. Check the workflow execution:
   - Go to **Executions** in n8n
   - You should see a successful execution
3. Check your Trello board:
   - A new card should appear in the configured list
   - Card should contain message details

### Troubleshooting

**Webhook not receiving messages:**
- Verify webhook URL is correct in Meta Developer Console
- Check that webhook is subscribed to "messages" field
- Ensure n8n instance is publicly accessible
- Check n8n execution logs for errors

**Trello card not created:**
- Verify Trello credentials are valid
- Check that board and list IDs are correctly configured
- Look at execution details in n8n for specific error messages

**Messages missing information:**
- Check WhatsApp webhook payload structure
- Different message types (image, video, etc.) may need additional handling
- Review the node's JSON output to see actual data structure

## Customization

### Modify Card Content

Edit the **Create Trello Card** node parameters:

```javascript
// Card Name (using n8n expressions)
={{ $json.body.entry[0].changes[0].value.messages[0].from }} - {{ $json.body.entry[0].changes[0].value.messages[0].timestamp }}

// Card Description
**From:** {{ $json.body.entry[0].changes[0].value.messages[0].from }}
**Message:** {{ $json.body.entry[0].changes[0].value.messages[0].text?.body }}
```

### Add Labels

In the **Create Trello Card** node, under **Additional Fields**:
- Add **Labels** field
- Select or create labels for categorization

### Add Due Dates

- Add **Due Date** field in additional fields
- Use expressions to set dates dynamically

### Filter Messages

Add a **Filter** node between WhatsApp Trigger and Trello:
- Filter by sender
- Filter by message content
- Filter by time of day

## WhatsApp Message Types Supported

This workflow currently handles:
- ✅ Text messages
- ⚠️ Image messages (URL captured, not image itself)
- ⚠️ Video messages (URL captured)
- ⚠️ Document messages (URL captured)
- ⚠️ Audio messages (URL captured)

To handle media messages, you'll need to:
1. Add a node to download media from WhatsApp
2. Upload to Trello as attachment (requires additional configuration)

## Webhook Payload Structure

WhatsApp sends webhooks in this format:

```json
{
  "object": "whatsapp_business_account",
  "entry": [{
    "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
    "changes": [{
      "value": {
        "messaging_product": "whatsapp",
        "metadata": {
          "display_phone_number": "PHONE_NUMBER",
          "phone_number_id": "PHONE_NUMBER_ID"
        },
        "contacts": [{
          "profile": {
            "name": "CONTACT_NAME"
          },
          "wa_id": "WHATSAPP_ID"
        }],
        "messages": [{
          "from": "SENDER_PHONE_NUMBER",
          "id": "MESSAGE_ID",
          "timestamp": "TIMESTAMP",
          "text": {
            "body": "MESSAGE_CONTENT"
          },
          "type": "text"
        }]
      },
      "field": "messages"
    }]
  }]
}
```

## Security Considerations

1. **Webhook Security**: Consider adding webhook signature verification
2. **Credentials**: Store Trello credentials securely in n8n
3. **Access Control**: Limit who can access your n8n instance
4. **Data Privacy**: Be mindful of storing customer messages in Trello

## Additional Resources

- [n8n Documentation](https://docs.n8n.io)
- [WhatsApp Business API Documentation](https://developers.facebook.com/docs/whatsapp)
- [Trello API Documentation](https://developer.atlassian.com/cloud/trello/)
- [n8n WhatsApp Node](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.whatsapp/)

## Support

For issues with:
- **n8n**: Check n8n community forum or GitHub
- **WhatsApp API**: Contact Meta Support
- **Trello API**: Check Atlassian developer documentation

## License

This workflow is provided as-is for use with n8n automation platform.
