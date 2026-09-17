STRINGS = {
    "ru": {
        "welcome": "привет! я бот пидор. выбираю случайного человека в чате каждый день.\n\nвыбери язык / choose language:",
        "lang_chosen": "язык установлен: русский",
        "pidor_joined": "ты добавлен в список! используй /pidor чтобы узнать кто сегодняшний пидор.",
        "pidor_already_joined": "ты уже в списке!",
        "pidor_left": "ты удален из списка!",
        "pidor_not_in_list": "ты не в списке!",
        "pidor_no_participants": "нет участников! используй /pidorjoin чтобы присоединиться.",
        "pidor_result": "{username} - сегодняшний пидор!",
        "pidor_cached": "{username} - сегодняшний пидор! (уже выбран сегодня)",
        "lang_set": "язык установлен: русский",
        "lang_invalid": "доступные языки: en, ru",
        "furry_tuesday": "фурри вторник!",
        "femboy_friday": "фембой пятница!",
        "help": "команды:\n/pidorjoin - присоединиться\n/pidorleave - покинуть список\n/pidor - выбрать случайного пользователя\n/pidortop - топ участников\n/lang en/ru - выбрать язык",
        "pidortop_title": "топ пидоров за все время:",
        "pidortop_empty": "никто еще не был выбран!",
        "pidortop_entry": "#{rank} {username} - {count} раз(а)",
        "no_username": "-set username first-",
    },
    "en": {
        "welcome": "hi! i'm pidor bot. i pick a random person in the chat every day.\n\nchoose language / выбери язык:",
        "lang_chosen": "language set: english",
        "pidor_joined": "you've been added to the list! use /pidor to find out who today's chosen one is.",
        "pidor_already_joined": "you're already in the list!",
        "pidor_left": "you've been removed from the list!",
        "pidor_not_in_list": "you're not in the list!",
        "pidor_no_participants": "no participants! use /pidorjoin to join.",
        "pidor_result": "{username} - today's chosen gay!",
        "pidor_cached": "{username} - today's chosen gay! (already chosen today)",
        "lang_set": "language set: english",
        "lang_invalid": "available languages: en, ru",
        "furry_tuesday": "furry tuesday!",
        "femboy_friday": "femboy friday!",
        "help": "commands:\n/pidorjoin - join the list\n/pidorleave - leave the list\n/pidor - pick a random user\n/pidortop - top chosen members\n/lang en/ru - set language",
        "pidortop_title": "top chosen members all time:",
        "pidortop_empty": "nobody has been chosen yet!",
        "pidortop_entry": "#{rank} {username} - {count} time(s)",
        "no_username": "-set username first-",
    },
}


def t(key, lang="ru"):
    return STRINGS.get(lang, STRINGS.get("ru", {})).get(key, STRINGS.get("ru", {}).get(key, key))


def t_fmt(key, lang, args=None):
    s = t(key, lang)
    if args:
        for k, v in args.items():
            s = s.replace(k, v)
    return s
