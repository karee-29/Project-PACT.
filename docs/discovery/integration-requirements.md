# Integration Requirements

## Existing Systems (Seller 01)
- **Storefront / Order Management:** `aopc.in` web admin panel
- **Customer Communication:** WhatsApp Business & Instagram DMs
- **Data Storage:** Google Sheets
- **Dispatch / Shipping:** Courier aggregator panel

## Approved v1 Integration Approach
To avoid external API verification delays and protect live storefront operations during the pilot:
- **Order Intake:** Lightweight CSV/JSON upload or manual entry inside PACT.
- **Reply Intake:** Pasted or simulated customer reply snippets mapped to each order ID.
- **Output:** Merchant-approved dispatch queue ready for label generation.