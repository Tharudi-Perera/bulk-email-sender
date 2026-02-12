import streamlit as st
import streamlit.components.v1 as components
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.utils import formataddr
import os

def send_emails(sender_email, sender_password, sender_name, subject, body, to_list, attachment_path=None, is_html=True):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)

        for recipient in to_list:
            msg = MIMEMultipart()
            msg["From"] = formataddr((sender_name, sender_email))
            msg["To"] = recipient.strip()
            msg["Subject"] = subject
            
            # Attach body as HTML or plain text
            if is_html:
                msg.attach(MIMEText(body, "html"))
            else:
                msg.attach(MIMEText(body, "plain"))

            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, "rb") as f:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
                    msg.attach(part)

            server.sendmail(sender_email, recipient.strip(), msg.as_string())

        server.quit()
        return True, "✅ Emails sent successfully!"

    except Exception as e:
        return False, f"❌ Error: {str(e)}"


def apply_html_formatting(text, format_type):
    """Apply HTML formatting to text"""
    if not text:
        return text
    
    format_map = {
        'bold': ('<strong>', '</strong>'),
        'italic': ('<em>', '</em>'),
        'underline': ('<u>', '</u>'),
        'heading': ('<h3>', '</h3>'),
        'link': ('<a href="URL_HERE">', '</a>'),
        'line_break': ('<br>', ''),
    }
    
    if format_type in format_map:
        start_tag, end_tag = format_map[format_type]
        return f"{start_tag}{text}{end_tag}"
    return text


def rich_text_editor(default_value="", key="editor", height=400):
    """
    Rich text editor with Gmail-like formatting toolbar
    Returns the HTML content
    """
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link href="https://cdn.quilljs.com/1.3.6/quill.snow.css" rel="stylesheet">
        <style>
            body {{
                margin: 0;
                padding: 10px;
                background-color: #f9f9f9;
            }}
            #editor-container {{
                height: {height}px;
                background-color: white;
                border: 1px solid #ccc;
                border-radius: 4px;
            }}
            .ql-toolbar {{
                background-color: #f8f9fa;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                border: 1px solid #ccc;
            }}
            .ql-container {{
                font-family: Arial, sans-serif;
                font-size: 14px;
                border-bottom-left-radius: 4px;
                border-bottom-right-radius: 4px;
            }}
            .ql-editor {{
                min-height: {height - 100}px;
            }}
            .ql-editor.ql-blank::before {{
                color: #aaa;
                content: attr(data-placeholder);
                font-style: italic;
            }}
        </style>
    </head>
    <body>
        <div id="toolbar-container">
            <span class="ql-formats">
                <select class="ql-font" title="Font">
                    <option selected>Sans Serif</option>
                    <option value="serif">Serif</option>
                    <option value="monospace">Monospace</option>
                </select>
                <select class="ql-size" title="Size">
                    <option value="small">Small</option>
                    <option selected>Normal</option>
                    <option value="large">Large</option>
                    <option value="huge">Huge</option>
                </select>
            </span>
            <span class="ql-formats">
                <button class="ql-bold" title="Bold"></button>
                <button class="ql-italic" title="Italic"></button>
                <button class="ql-underline" title="Underline"></button>
                <button class="ql-strike" title="Strike"></button>
            </span>
            <span class="ql-formats">
                <select class="ql-color" title="Text Color"></select>
                <select class="ql-background" title="Background Color"></select>
            </span>
            <span class="ql-formats">
                <button class="ql-list" value="ordered" title="Numbered List"></button>
                <button class="ql-list" value="bullet" title="Bullet List"></button>
                <select class="ql-align" title="Alignment">
                    <option selected>Left</option>
                    <option value="center">Center</option>
                    <option value="right">Right</option>
                    <option value="justify">Justify</option>
                </select>
            </span>
            <span class="ql-formats">
                <button class="ql-link" title="Insert Link"></button>
            </span>
            <span class="ql-formats">
                <button class="ql-clean" title="Clear Formatting"></button>
            </span>
        </div>
        <div id="editor-container"></div>
        <input type="hidden" id="content-store" value="">
        
        <script src="https://cdn.quilljs.com/1.3.6/quill.js"></script>
        <script>
            var quill = new Quill('#editor-container', {{
                modules: {{
                    toolbar: '#toolbar-container'
                }},
                placeholder: 'Type your email body here... Use the toolbar above to format your text.',
                theme: 'snow'
            }});
            
            // Load default content from session storage if available
            var savedContent = sessionStorage.getItem('quill_content_' + '{key}');
            if (savedContent) {{
                try {{
                    quill.clipboard.dangerouslyPasteHTML(savedContent);
                }} catch(e) {{
                    console.error('Error loading saved content:', e);
                }}
            }}
            
            // Function to send content to Streamlit
            function sendToStreamlit() {{
                try {{
                    var htmlContent = quill.root.innerHTML;
                    var textContent = quill.getText().trim();
                    
                    // Save to session storage
                    sessionStorage.setItem('quill_content_' + '{key}', htmlContent);
                    sessionStorage.setItem('quill_text_' + '{key}', textContent);
                    
                    // Only send non-empty content
                    if (textContent.length > 0) {{
                        window.parent.postMessage({{
                            type: 'streamlit:setComponentValue',
                            value: htmlContent
                        }}, '*');
                    }} else {{
                        window.parent.postMessage({{
                            type: 'streamlit:setComponentValue',
                            value: ''
                        }}, '*');
                    }}
                }} catch(e) {{
                    console.error('Error sending to Streamlit:', e);
                }}
            }}
            
            // Send content when it changes
            quill.on('text-change', function() {{
                sendToStreamlit();
            }});
            
            // Initial update
            setTimeout(function() {{
                sendToStreamlit();
            }}, 100);
            
            // Make sure to send on page unload
            window.addEventListener('beforeunload', sendToStreamlit);
        </script>
    </body>
    </html>
    """
    
    try:
        component_value = components.html(html_code, height=height + 150, scrolling=True)
        
        # Store in session state immediately if we get a value
        if component_value is not None and isinstance(component_value, str):
            if 'editor_content' not in st.session_state:
                st.session_state['editor_content'] = {}
            st.session_state['editor_content'][key] = component_value
            return component_value
        elif 'editor_content' in st.session_state and key in st.session_state['editor_content']:
            return st.session_state['editor_content'][key]
        else:
            return ""
    except Exception as e:
        st.error(f"Editor error: {str(e)}")
        return ""


# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="📧 Multi Email Sender", page_icon="📨", layout="centered")
st.title("📧 Bulk Email Sender")
st.write("Send personalized emails with attachments to multiple recipients easily.")

# Initialize session state for email body
if 'email_body_html' not in st.session_state:
    st.session_state.email_body_html = ""

# Form for better state handling
with st.form("email_form", clear_on_submit=False):  
    sender_email = st.text_input("Your Email (Gmail recommended)")
    sender_password = st.text_input("App Password", type="password")
    with st.expander("❓ How to get a Google App Password"):
        st.markdown("""
        - Go to your [Google Account Security Settings](https://myaccount.google.com/security).
        - Enable **2-Step Verification**.
        - Then create an **App Password** under the "App passwords" section.
        - Use this instead of your normal Gmail password.
        """)
    sender_name = st.text_input("Your Name (as it should appear)")
    subject = st.text_input("Email Subject")
    
    # Rich text editor for email body
    st.write("**Email Body** (Use the formatting toolbar below)")
    
    recipients_input = st.text_area("Recipients (one per line or comma separated)", height=100)
    attachment = st.file_uploader("Upload PDF Attachment", type=["pdf"])

    submitted = st.form_submit_button("📨 Send Emails")

# Rich text editor outside the form for better interactivity
st.write("---")
st.write("### ✍️ Compose Your Email")

# Initialize text content in session state
if 'email_text_content' not in st.session_state:
    st.session_state.email_text_content = ""

# Formatting toolbar with quick insert buttons
st.write("**Quick Formatting Tools:**")
col1, col2, col3, col4, col5, col6, col7 = st.columns(7)

with col1:
    if st.button("**B** Bold", help="Insert bold tags", key="btn_bold", use_container_width=True):
        st.session_state.email_text_content += "<strong>your text</strong>"
        st.rerun()
with col2:
    if st.button("*I* Italic", help="Insert italic tags", key="btn_italic", use_container_width=True):
        st.session_state.email_text_content += "<em>your text</em>"
        st.rerun()
with col3:
    if st.button("U̲ Underline", help="Insert underline tags", key="btn_underline", use_container_width=True):
        st.session_state.email_text_content += "<u>your text</u>"
        st.rerun()
with col4:
    if st.button("🔗 Link", help="Insert link", key="btn_link", use_container_width=True):
        st.session_state.email_text_content += '<a href="URL">link text</a>'
        st.rerun()
with col5:
    if st.button("↵ Break", help="Insert line break", key="btn_br", use_container_width=True):
        st.session_state.email_text_content += "<br>"
        st.rerun()
with col6:
    if st.button("• List", help="Insert bullet list", key="btn_list", use_container_width=True):
        st.session_state.email_text_content += "<ul><li>Item 1</li><li>Item 2</li></ul>"
        st.rerun()
with col7:
    if st.button("🗑️ Clear", help="Clear all content", key="btn_clear", use_container_width=True):
        st.session_state.email_text_content = ""
        st.rerun()

# Text area for email body
email_body = st.text_area(
    "Email Body",
    value=st.session_state.email_text_content,
    height=350,
    placeholder="Type your email here... Use the buttons above to add formatting, or type HTML tags directly.\n\nExample:\n<strong>Bold text</strong>\n<em>Italic text</em>\n<br> for line breaks",
    key="email_body_input",
    help="You can type HTML tags directly or use the formatting buttons above"
)

# Update session state
if email_body != st.session_state.email_text_content:
    st.session_state.email_text_content = email_body

# Show formatting instructions
with st.expander("ℹ️ How to format your email"):
    st.markdown("""
    **Simple Formatting Tags:**
    - `<strong>Bold text</strong>` → **Bold text**
    - `<em>Italic text</em>` → *Italic text*
    - `<u>Underlined</u>` → <u>Underlined</u>
    - `<h3>Heading</h3>` → Large heading
    - `<br>` → Line break
    - `<a href="URL">Link text</a>` → Clickable link
    - `<ul><li>Item 1</li><li>Item 2</li></ul>` → Bullet list
    
    **Quick formatting buttons above will help you insert these tags!**
    """)

# Convert to proper HTML and store
if email_body:
    # Store the content with proper HTML structure
    st.session_state.email_body_html = f"<div>{email_body}</div>"
    
    # Show character count
    import re
    text_only = re.sub('<[^<]+?>', '', email_body)
    char_count = len(text_only.strip())
    if char_count > 0:
        st.success(f"✅ Email body ready: {char_count} characters")
    
    # Preview section
    with st.expander("📧 Preview Your Formatted Email"):
        st.markdown("**This is how your email will look:**")
        st.markdown(f"<div style='border: 1px solid #ddd; padding: 15px; border-radius: 5px; background: white;'>{email_body}</div>", unsafe_allow_html=True)
else:
    st.session_state.email_body_html = ""


if submitted:
    recipients = []
    if recipients_input:
        recipients = [r.strip() for r in recipients_input.replace(",", "\n").split("\n") if r.strip()]

    # Get the email body from session state
    body = st.session_state.email_body_html
    
    # Validate plain text content exists
    import re
    text_only = ""
    if body:
        text_only = re.sub('<[^<]+?>', '', body).strip()
    
    if not (sender_email and sender_password and sender_name and subject and recipients):
        st.error("⚠️ Please fill all required fields (email, password, name, subject, recipients).")
    elif not text_only:
        st.error("⚠️ Please write your email body in the text area above.")
    else:
        # Save uploaded attachment temporarily
        attachment_path = None
        if attachment:
            attachment_path = attachment.name
            with open(attachment_path, "wb") as f:
                f.write(attachment.read())

        with st.spinner("📤 Sending emails..."):
            success, message = send_emails(
                sender_email, sender_password, sender_name, subject, body, recipients, attachment_path, is_html=True
            )

        if success:
            st.success(f"{message} Sent to {len(recipients)} recipient(s).")
            # Clear the email body after successful send
            st.session_state.email_body_html = ""
            st.balloons()
        else:
            st.error(message)

        # Cleanup temp file
        if attachment_path and os.path.exists(attachment_path):
            os.remove(attachment_path)

# ---------------------------
# Footer / Watermark
# ---------------------------
st.markdown(
    """
    <p style='text-align: center; color: gray; font-size: 20px;'>
        Created by Nuwantha Lakshan
    </p>
    """,
    unsafe_allow_html=True
)