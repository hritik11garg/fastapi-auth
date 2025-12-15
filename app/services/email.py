# Simple email sender placeholder for dev (implement with aiosmtplib or external provider in prod)
async def send_reset_email(to_email: str, reset_link: str):
    print(f"Sending password reset email to {to_email}: {reset_link}")
