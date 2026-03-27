from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

def index(request):
    return render(request, 'index.html')
    
    
    
import json
import mailtrap as mt
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

MAILTRAP_TOKEN = "1c99ea334127addc8c6605111042142d"
SENDER_EMAIL   = "hello@nyredeals.com"
SENDER_NAME    = "NYRE Deals"
RECIPIENT_EMAIL = "onyebuchifestus77@gmail.com"

# ── Shared email base template (Black & White Professional Design) ──
def base_email(title, tag_color, tag_label, rows_html, note_html=""):
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{title}</title>
</head>
<body style="margin:0;padding:0;background:#FFFFFF;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#FFFFFF;padding:40px 16px;">
   <tr>
    <td align="center">
      <table width="600" cellpadding="0" cellspacing="0" border="0"
             style="max-width:600px;width:100%;background:#FFFFFF;border-radius:12px;
                    border:1px solid #E5E5E5;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.05);">

        <!-- HEADER -->
        <tr>
          <td style="background:#000000;padding:36px 40px 32px;border-bottom:1px solid #E5E5E5;">
            <table width="100%" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td>
                  <span style="display:inline-block;font-size:10px;font-weight:700;
                               letter-spacing:3px;text-transform:uppercase;
                               color:{tag_color};
                               background:#F5F5F5;
                               border:1px solid #E5E5E5;
                               padding:5px 12px;border-radius:4px;
                               margin-bottom:14px;">{tag_label}</span>
                  <h1 style="margin:0;font-size:26px;font-weight:600;color:#000000;
                             letter-spacing:-0.3px;line-height:1.2;">{title}</h1>
                  <p style="margin:8px 0 0;font-size:13px;color:#666666;
                            letter-spacing:0.5px;">New York Real Estate Deals &nbsp;·&nbsp; nyredeals.com</p>
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- BODY -->
        <tr>
          <td style="padding:32px 40px;background:#FFFFFF;">
            <table width="100%" cellpadding="0" cellspacing="0" border="0">
              {rows_html}
            </table>
          </td>
        </tr>

        {note_html}

        <!-- FOOTER -->
        <tr>
          <td style="padding:20px 40px 28px;background:#F9F9F9;border-top:1px solid #E5E5E5;">
            <p style="margin:0;font-size:11px;color:#999999;
                      letter-spacing:0.5px;text-align:center;">
              &copy; 2026 NYRE Deals &nbsp;·&nbsp; New York City, NY
              &nbsp;·&nbsp; hello@nyredeals.com
            </p>
          </td>
        </tr>

      </table>
    </td>
  </tr>
</table>
</body>
</html>
"""


def section_header(label):
    return f"""
<tr>
  <td colspan="2"
      style="padding:22px 0 10px;
             font-size:10px;font-weight:700;letter-spacing:3px;
             text-transform:uppercase;color:#333333;
             border-bottom:1px solid #E5E5E5;
             padding-bottom:10px;">
    {label}
  </td>
</tr>
"""


def field_row(label, value, full_width=False):
    if not value:
        value = "<span style='color:#999999;font-style:italic;'>—</span>"
    if full_width:
        return f"""
<tr>
  <td colspan="2" style="padding:10px 0;border-bottom:1px solid #F0F0F0;">
    <p style="margin:0 0 4px;font-size:10px;font-weight:600;letter-spacing:2px;
              text-transform:uppercase;color:#666666;">{label}</p>
    <p style="margin:0;font-size:14px;color:#333333;line-height:1.6;">{value}</p>
  </td>
</tr>
"""
    return f"""
<tr>
  <td width="50%" valign="top"
      style="padding:10px 12px 10px 0;border-bottom:1px solid #F0F0F0;">
    <p style="margin:0 0 4px;font-size:10px;font-weight:600;letter-spacing:2px;
              text-transform:uppercase;color:#666666;">{label}</p>
    <p style="margin:0;font-size:14px;color:#333333;line-height:1.6;">{value}</p>
  </td>
"""


def field_row_pair(label1, val1, label2, val2):
    """Two fields side by side in one row."""
    def cell(label, value):
        if not value:
            value = "<span style='color:#999999;font-style:italic;'>—</span>"
        return f"""
  <td width="50%" valign="top"
      style="padding:10px 12px 10px 0;border-bottom:1px solid #F0F0F0;">
    <p style="margin:0 0 4px;font-size:10px;font-weight:600;letter-spacing:2px;
              text-transform:uppercase;color:#666666;">{label}</p>
    <p style="margin:0;font-size:14px;color:#333333;line-height:1.6;">{value}</p>
  </td>
"""
    return f"<tr>{cell(label1, val1)}{cell(label2, val2)}</tr>"


def note_block(text):
    return f"""
<tr>
  <td style="padding:0 40px 28px;background:#FFFFFF;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr>
        <td style="background:#F9F9F9;border:1px solid #E5E5E5;
                   border-radius:8px;padding:16px 20px;">
          <p style="margin:0;font-size:12px;color:#666666;line-height:1.7;">
            {text}
          </p>
        </td>
      </tr>
    </table>
  </td>
</tr>
"""


# ── BUYER INQUIRY ─────────────────────────────────────────────────
@csrf_exempt
@require_POST
def buyer_inquiry(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"message": "Invalid request data."}, status=400)

    required = ["first_name", "last_name", "email", "investment_budget", "purchase_method"]
    for field in required:
        if not data.get(field, "").strip():
            return JsonResponse({"message": f"{field.replace('_', ' ').title()} is required."}, status=400)

    full_name = f"{data['first_name'].strip()} {data['last_name'].strip()}"

    rows = (
        section_header("Contact Information")
        + field_row_pair("Full Name", full_name, "Email", data.get("email", ""))
        + field_row_pair("Phone", data.get("phone", ""), "", "")
        + section_header("Purchase Details")
        + field_row_pair("Investment Budget", data.get("investment_budget", ""), "Purchase Method", data.get("purchase_method", ""))
        + field_row_pair("Purchase Type", data.get("purchase_type", ""), "Purchase Plan", data.get("purchase_plan", ""))
        + field_row_pair("Pre-Approved / Proof of Funds", data.get("pre_approved", ""), "Timeline", data.get("timeline", ""))
        + section_header("Investment Criteria")
        + field_row_pair("Prioritizing", data.get("prioritizing", ""), "Property Types", data.get("property_types", ""))
        + field_row_pair("Preferred Areas", data.get("preferred_areas", ""), "Prior Investment", data.get("prior_investment", ""))
        + field_row("Property Goals", data.get("property_goals", ""), full_width=True)
        + field_row("Additional Notes", data.get("additional_notes", ""), full_width=True)
    )

    html_body = base_email(
        title="New Buyer Profile Submitted",
        tag_color="#000000",
        tag_label="Buyer Inquiry",
        rows_html=rows,
        note_html=note_block("This submission was received via the NYRE Deals buyer inquiry form. Review the profile and follow up if the buyer meets your qualification criteria."),
    )

    plain_body = f"""
NEW BUYER PROFILE — NYRE DEALS
================================
Name:             {full_name}
Email:            {data.get('email', '')}
Phone:            {data.get('phone', '') or '—'}

Budget:           {data.get('investment_budget', '')}
Purchase Method:  {data.get('purchase_method', '')}
Purchase Type:    {data.get('purchase_type', '') or '—'}
Purchase Plan:    {data.get('purchase_plan', '') or '—'}
Pre-Approved:     {data.get('pre_approved', '') or '—'}
Timeline:         {data.get('timeline', '') or '—'}

Prioritizing:     {data.get('prioritizing', '') or '—'}
Property Types:   {data.get('property_types', '') or '—'}
Preferred Areas:  {data.get('preferred_areas', '') or '—'}
Prior Investment: {data.get('prior_investment', '') or '—'}

Goals:
{data.get('property_goals', '') or '—'}

Additional Notes:
{data.get('additional_notes', '') or '—'}
""".strip()

    try:
        mail = mt.Mail(
            sender=mt.Address(email=SENDER_EMAIL, name=SENDER_NAME),
            to=[mt.Address(email=RECIPIENT_EMAIL)],
            subject=f"Buyer Profile — {full_name} | NYRE Deals",
            html=html_body,
            text=plain_body,
            category="Buyer Inquiry",
        )
        client = mt.MailtrapClient(token=MAILTRAP_TOKEN)
        client.send(mail)
    except Exception as e:
        return JsonResponse({"message": "Email could not be sent. Please try again."}, status=500)

    return JsonResponse({"message": "Buyer profile received successfully."}, status=200)


# ── REQUEST ACCESS ────────────────────────────────────────────────
@csrf_exempt
@require_POST
def request_access(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"message": "Invalid request data."}, status=400)

    required = ["first_name", "last_name", "email", "property_location"]
    for field in required:
        if not data.get(field, "").strip():
            return JsonResponse({"message": f"{field.replace('_', ' ').title()} is required."}, status=400)

    full_name = f"{data['first_name'].strip()} {data['last_name'].strip()}"

    rows = (
        section_header("Contact Information")
        + field_row_pair("Full Name", full_name, "Email", data.get("email", ""))
        + field_row_pair("Phone", data.get("phone", ""), "", "")
        + section_header("Property Request")
        + field_row("Desired Property Location", data.get("property_location", ""), full_width=True)
        + field_row_pair("Purchase Method", data.get("purchase_method", ""), "Pre-Approved / Proof of Funds", data.get("pre_approved", ""))
        + field_row("Property Goals", data.get("property_goals", ""), full_width=True)
    )

    html_body = base_email(
        title="New Deal Access Request",
        tag_color="#000000",
        tag_label="Access Request",
        rows_html=rows,
        note_html=note_block("This request was received via the NYRE Deals 'Request Access' form. Review the buyer's details and grant access if they meet your qualification criteria."),
    )

    plain_body = f"""
DEAL ACCESS REQUEST — NYRE DEALS
==================================
Name:              {full_name}
Email:             {data.get('email', '')}
Phone:             {data.get('phone', '') or '—'}

Property Location: {data.get('property_location', '')}
Purchase Method:   {data.get('purchase_method', '') or '—'}
Pre-Approved:      {data.get('pre_approved', '') or '—'}

Goals:
{data.get('property_goals', '') or '—'}
""".strip()

    try:
        mail = mt.Mail(
            sender=mt.Address(email=SENDER_EMAIL, name=SENDER_NAME),
            to=[mt.Address(email=RECIPIENT_EMAIL)],
            subject=f"Access Request — {full_name} | NYRE Deals",
            html=html_body,
            text=plain_body,
            category="Access Request",
        )
        client = mt.MailtrapClient(token=MAILTRAP_TOKEN)
        client.send(mail)
    except Exception as e:
        return JsonResponse({"message": "Email could not be sent. Please try again."}, status=500)

    return JsonResponse({"message": "Access request received successfully."}, status=200)


# ── SELLER INQUIRY ────────────────────────────────────────────────
@csrf_exempt
@require_POST
def seller_inquiry(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"message": "Invalid request data."}, status=400)

    required = ["first_name", "last_name", "email", "property_address"]
    for field in required:
        if not data.get(field, "").strip():
            return JsonResponse({"message": f"{field.replace('_', ' ').title()} is required."}, status=400)

    full_name = f"{data['first_name'].strip()} {data['last_name'].strip()}"

    rows = (
        section_header("Contact Information")
        + field_row_pair("Full Name", full_name, "Email", data.get("email", ""))
        + section_header("Property Details")
        + field_row("Property Address", data.get("property_address", ""), full_width=True)
        + field_row_pair("Property Type", data.get("property_type", ""), "Asking Price", data.get("asking_price", ""))
        + field_row("Details & Notes", data.get("details", ""), full_width=True)
    )

    html_body = base_email(
        title="New Property Listed for Sale",
        tag_color="#000000",
        tag_label="Seller Inquiry",
        rows_html=rows,
        note_html=note_block("This submission was received via the NYRE Deals seller inquiry form. Review the property details and reach out to the seller if it's a suitable fit for the buyer network."),
    )

    plain_body = f"""
SELLER INQUIRY — NYRE DEALS
=============================
Name:             {full_name}
Email:            {data.get('email', '')}

Property Address: {data.get('property_address', '')}
Property Type:    {data.get('property_type', '') or '—'}
Asking Price:     {data.get('asking_price', '') or '—'}

Details & Notes:
{data.get('details', '') or '—'}
""".strip()

    try:
        mail = mt.Mail(
            sender=mt.Address(email=SENDER_EMAIL, name=SENDER_NAME),
            to=[mt.Address(email=RECIPIENT_EMAIL)],
            subject=f"Property Listed — {data.get('property_address', full_name)} | NYRE Deals",
            html=html_body,
            text=plain_body,
            category="Seller Inquiry",
        )
        client = mt.MailtrapClient(token=MAILTRAP_TOKEN)
        client.send(mail)
    except Exception as e:
        return JsonResponse({"message": "Email could not be sent. Please try again."}, status=500)

    return JsonResponse({"message": "Property submitted successfully."}, status=200)