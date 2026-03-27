import mailtrap as mt

mail = mt.Mail(
    sender=mt.Address(email="hello@nyredeals.com", name="Mailtrap Test"),
    to=[mt.Address(email="onyebuchifestus77@gmail.com")],
    subject="You are awesome!",
    text="Congrats for sending test email with Mailtrap!",
    category="Integration Test",
)

client = mt.MailtrapClient(token="1c99ea334127addc8c6605111042142d")
response = client.send(mail)

print(response)