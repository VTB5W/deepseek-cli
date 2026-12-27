#!/usr/bin/python
import getpass, http.client, json, sys

def chat():
    print("7api.st · DeepSeek V4.1 Flash 1017 Abliterated · /clear — новый чат · /exit — выход")
    history = []
    key = ''
    while True:
        prompt = input("Вы > ").strip()
        if prompt == '/exit':
            return
        if prompt == '/clear':
            history.clear()
            continue
        if not prompt:
            continue
        if not key:
            if not sys.stdin.isatty():
                sys.exit("Откройте в терминале")
            key = getpass.getpass("Ключ 7api.st (ввод скрыт) > ").strip()
            if not key:
                continue
        messages = history + [dict(role='user', content=prompt)]
        body = json.dumps(dict(model='deepseek-v4.1-flash-1017-abliterated', messages=messages))
        conn = http.client.HTTPSConnection('7api.st', timeout=180)
        try:
            conn.request('POST','/v1/chat/completions',body,{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            response = conn.getresponse()
            if response.status != 200:
                print("Ошибка 7API, HTTP",response.status)
                if response.status == 401:
                    key = ''
                continue
            answer = json.load(response)['choices'][0]['message']['content']
            print("DeepSeek >", ''.join(c for c in answer if c.isprintable() or c in '\n\t'))
            history = messages + [dict(role='assistant', content=answer)]
        except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, IndexError):
            print("Не удалось получить ответ от 7API.")
        finally:
            conn.close()

if __name__ == '__main__':
    try:
        chat()
    except (KeyboardInterrupt, EOFError):
        print()
