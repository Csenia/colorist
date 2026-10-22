import os, smtplib, ssl
from dotenv import load_dotenv
load_dotenv()

host    = os.environ['MAIL_SERVER']
port    = int(os.environ['MAIL_PORT'])
user    = os.environ['MAIL_USERNAME']
pwd     = os.environ['MAIL_PASSWORD']
sender  = os.environ.get('MAIL_DEFAULT_SENDER', user)
use_ssl = os.environ.get('MAIL_USE_SSL', 'false').lower() == 'true'
use_tls = os.environ.get('MAIL_USE_TLS', 'false').lower() == 'true'

print(f'>>> host={host} port={port} ssl={use_ssl} tls={use_tls}')
print(f'>>> user={user}')
print(f'>>> sender={sender}')
print(f'>>> pwd_len={len(pwd)}')

try:
    if use_ssl:
        print('>>> SMTP_SSL connect...')
        s = smtplib.SMTP_SSL(host, port, timeout=20, context=ssl.create_default_context())
    else:
        print('>>> SMTP connect...')
        s = smtplib.SMTP(host, port, timeout=20)
        s.ehlo()
        if use_tls:
            print('>>> starttls...')
            s.starttls(context=ssl.create_default_context())
            s.ehlo()

    s.set_debuglevel(1)   # ← весь диалог с сервером
    print('>>> login...')
    s.login(user, pwd)
    print('>>> login OK')

    msg = (
        f'From: {sender}\r\n'
        f'To: {user}\r\n'
        f'Subject: test\r\n'
        f'\r\n'
        f'Hello!\r\n'
    )
    print('>>> sendmail...')
    s.sendmail(sender, [user], msg.encode('utf-8'))
    print('>>> sendmail OK')
    s.quit()
    print('>>> ВСЁ ОК')
except Exception as e:
    print('>>> FAIL:', type(e).__name__, e)