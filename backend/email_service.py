from pydantic import BaseModel
from typing import Optional, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from pathlib import Path

class EmailConfig(BaseModel):
    use_smtp: bool = False
    host: str = "smtp.gmail.com"
    port: int = 587
    username: str = ""
    password: str = ""
    recipient_email: str = ""

class EmailData(BaseModel):
    email: str
    name: Optional[str] = None
    message: Optional[str] = None
    form_type: str = "contact"  # contact, subscribe, order
    subject: Optional[str] = None
    attachments: Optional[List[str]] = None

class EmailService:
    def __init__(self, config_path: str = "backend/config.json"):
        self.config = self.load_config(config_path)
    
    def load_config(self, config_path: str) -> EmailConfig:
        """Load email configuration from JSON file"""
        config_file = Path(config_path)
        if config_file.exists():
            import json
            with open(config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return EmailConfig(**data)
        else:
            # Return default configuration
            return EmailConfig()
    
    def get_subject(self, form_type: str) -> str:
        """Get subject based on form type"""
        subjects = {
            "contact": "A message from your site visitor",
            "subscribe": "Subscribe request",
            "order": "Order request"
        }
        return subjects.get(form_type, "A message from your site visitor")
    
    def create_html_template(self, email_data: EmailData) -> str:
        """Create HTML email template"""
        subject = email_data.subject or self.get_subject(email_data.form_type)
        
        html_content = f"""
        <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
        <html xmlns="http://www.w3.org/1999/xhtml">
          <head> 
            <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
            <meta name="viewport" content="initial-scale=1.0" />
            <meta name="format-detection" content="telephone=no" />
            <title>{subject}</title>
            <style type="text/css">  
            #outlook a {{
              padding: 0;
            }}
            body {{
              width: 100% !important;
              -webkit-text-size-adjust: 100%;
              -ms-text-size-adjust: 100%;
              margin: 0;
              padding: 0;
            }}
            .ExternalClass {{
              width: 100%;
            }}
            .ExternalClass,
            .ExternalClass span,
            .ExternalClass font,
            .ExternalClass td,
            .ExternalClass div {{
              line-height: 100%;
            }}
            .ExternalClass p {{
              line-height: inherit;
            }}
            #body-layout {{
              margin: 0;
              padding: 0;
              width: 100% !important;
              line-height: 100% !important;
            }}
            img {{
              display: block;
              outline: none;
              text-decoration: none;
              -ms-interpolation-mode: bicubic;
            }}
            a img {{
              border: none;
            }}
            table td {{
              border-collapse: collapse;
            }}
            table {{
              border-collapse: collapse;
              mso-table-lspace: 0pt;
              mso-table-rspace: 0pt;
            }}
            a {{
              color: orange;
              outline: none;
            }}
            </style>
          </head>
          <body id="body-layout" style="background: #406c8d;">
            <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td align="center" valign="top" style="padding: 0 15px;background: #406c8d;">
                  <table align="center" cellpadding="0" cellspacing="0" border="0">
                    <tr>
                      <td height="15" style="height: 15px; line-height:15px;"></td>
                    </tr>
                    <tr>
                      <td width="600" align="center" valign="top" style="border-radius: 4px; overflow: hidden; box-shadow: 3px 3px 6px 0 rgba(0,0,0,0.2);background: #dde1e6;">
                        <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                          <tr>
                            <td align="center" valign="top" style="border-top-left-radius: 4px; border-top-right-radius: 4px; overflow: hidden; padding: 0 20px;background: #302f35;">
                              <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                  <td height="30" style="height: 30px; line-height:30px;"></td>
                                </tr>
                                <tr>
                                  <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 32px; mso-line-height-rule: exactly; line-height: 32px; font-weight: 400; letter-spacing: 1px;color: #ffffff;">Notification</td>
                                </tr>
                                <tr>
                                  <td height="30" style="height: 30px; line-height:30px;"></td>
                                </tr>
                              </table>
                            </td>
                          </tr>
                          <tr>
                            <td align="center" valign="top" style="padding: 0 20px;">
                              <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                  <td height="30" style="height: 30px; line-height:30px;"></td>
                                </tr> 
                                <tr> 
                                  <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 22px; font-weight: 400;color: #302f35;">Hi, someone left a message for you at {os.environ.get('SERVER_NAME', 'your website')}</td> 
                                </tr>
                                <tr> 
                                  <td height="20" style="height: 20px; line-height:20px;"></td>
                                </tr>
                                <tr>
                                  <td align="center" valign="top">
                                    <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                      <tr>
                                        <td align="center" valign="top" style="background: #d1d5da;">
                                          <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                              <td height="1" style="height: 1px; line-height:1px;"></td>
                                            </tr>
                                          </table>
                                        </td>
                                      </tr>
                                      <tr>
                                        <td align="center" valign="top" style="background: #e4e6e9;">
                                          <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                              <td height="2" style="height: 2px; line-height:2px;"></td>
                                            </tr>
                                          </table>
                                        </td>
                                      </tr>
                                    </table>
                                  </td>
                                </tr>
                                <tr>
                                  <td height="20" style="height: 20px; line-height:20px;"></td>
                                </tr>
                                <tr>
                                  <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 24px; mso-line-height-rule: exactly; line-height: 30px; font-weight: 700;color: #302f35;">
                                  	{subject}
                                  </td>
                                </tr>
                                <tr>
                                  <td height="20" style="height: 20px; line-height:20px;"></td>
                                </tr>
                                <tr>
                                  <td align="center" valign="top">
                                    <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                      <tr>
                                        <td align="center" valign="top">
                                          <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                              <td width="110" align="left" valign="top" style="padding: 0 10px 0 0;font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;font-weight: 700;">Email:</td>
                                              <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;">{email_data.email}</td> 
                                            </tr> 
                                          	<tr> 
                                              <td width="110" align="left" valign="top" style="padding: 0 10px 0 0;font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;font-weight: 700;">Name:</td>
                                              <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;">{email_data.name or 'Not provided'}</td>
                                            </tr>
                                          	<tr> 
                                              <td width="110" align="left" valign="top" style="padding: 0 10px 0 0;font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;font-weight: 700;">Form Type:</td>
                                              <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;">{email_data.form_type}</td>
                                            </tr>
                                          	<tr> 
                                              <td width="110" align="left" valign="top" style="padding: 0 10px 0 0;font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;font-weight: 700;">Message:</td>
                                              <td align="left" valign="top" style="font-family: Arial, sans-serif; font-size: 14px; mso-line-height-rule: exactly; line-height: 20px; font-weight: 400;color: #302f35;">{email_data.message or 'No message provided'}</td>
                                            </tr>
                                          </table>
                                        </td>
                                      </tr>
                                      <tr>
                                        <td height="12" style="height: 12px; line-height:12px;"></td>
                                      </tr>
                                    </table>
                                  </td>
                                </tr>
                                <tr>
                                  <td height="40" style="height: 40px; line-height:40px;"></td>
                                </tr>
                              </table>
                            </td>
                          </tr>
                        </table>
                      </td>
                    </tr>
                    <tr>
                      <td height="20" style="height: 20px; line-height:20px;"></td>
                    </tr>
                    <tr>
                      <td width="600" align="center" valign="top">
                        <table width="100%" align="center" cellpadding="0" cellspacing="0" border="0">
                          <tr>
                            <td align="center" valign="top" style="font-family: Arial, sans-serif; font-size: 12px; mso-line-height-rule: exactly; line-height: 18px; font-weight: 400;color: #a1b4c4;">This is an automatically generated email, please do not reply.</td>
                          </tr>
                        </table>
                      </td>
                    </tr>
                    <tr>
                      <td height="20" style="height: 20px; line-height:20px;"></td>
                    </tr>
                  </table>
                </td>
              </tr>
            </table>
          </body>
        </html>
        """
        return html_content
    
    def send_email(self, email_data: EmailData) -> bool:
        """Send email using SMTP or alternative method"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = email_data.subject or self.get_subject(email_data.form_type)
            msg['From'] = email_data.email
            msg['To'] = self.config.recipient_email
            
            # Create HTML content
            html_content = self.create_html_template(email_data)
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Add attachments if any
            if email_data.attachments:
                for file_path in email_data.attachments:
                    if os.path.exists(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(file_path)}'
                        )
                        msg.attach(part)
            
            # Send email
            if self.config.use_smtp:
                # Use SMTP
                with smtplib.SMTP(self.config.host, self.config.port) as server:
                    server.starttls()
                    server.login(self.config.username, self.config.password)
                    server.send_message(msg)
            else:
                # For non-SMTP, we could implement alternative methods
                # For now, we'll just print the message as a demonstration
                print(f"Email would be sent to {self.config.recipient_email}")
                print(f"Subject: {msg['Subject']}")
                print(f"From: {msg['From']}")
                print("Body: HTML content created")
            
            return True
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False