from datetime import datetime
from datetime import timedelta

from ovos_number_parser import pronounce_number
from ovos_utils.time import now_local

WEEKDAYS_GL = {
    0: "luns",
    1: "martes",
    2: "mércores",
    3: "xoves",
    4: "venres",
    5: "sábado",
    6: "domingo"
}
MONTHS_GL = {
    1: "xaneiro",
    2: "febreiro",
    3: "marzo",
    4: "abril",
    5: "maio",
    6: "xuño",
    7: "xullo",
    8: "agosto",
    9: "setembro",
    10: "outubro",
    11: "novembro",
    12: "decembro"
}


def nice_year_gl(dt, bc=False):
    """
        Formatea un ano nunha forma pronunciable.

        Por exemplo, xera 'mil novecentos oitenta e catro' para o ano 1984.

        Args:
            dt (datetime): data a formatar (asúmise que xa está na zona horaria local)
            bc (bool): engade a.C. despois do ano (Python non soporta datas a.C. en datetime)
        Returns:
            (str): O ano formatado como cadea
    """
    year = pronounce_number(dt.year, lang="gl")
    if bc:
        return f"{year} a.C."
    return year


# Weekday and month names are common nouns and take a lowercase initial.
# RAG Normas ortográficas e morfolóxicas, 4 "O uso das maiúsculas", lists
# the cases for a capital, and these names are not among them. The RAG
# dictionary writes "En xaneiro fago eu anos" and "O luns é día de traballo".
def nice_weekday_gl(dt):
    return WEEKDAYS_GL[dt.weekday()]


def nice_month_gl(dt):
    return MONTHS_GL[dt.month]


def nice_day_gl(dt, date_format='DMY', include_month=True):
    if include_month:
        month = nice_month_gl(dt)
        if date_format == 'MDY':
            return "{} {}".format(month, dt.strftime("%d").lstrip("0"))
        else:
            return "{} {}".format(dt.strftime("%d").lstrip("0"), month)
    return dt.strftime("%d").lstrip("0")


def nice_date_time_gl(dt, now=None, use_24hour=False, use_ampm=False):
    """
        Formatea unha data e hora de maneira pronunciable.

        Por exemplo, xera 'martes, cinco de xuño de 2018 ás cinco e media'.

        Args:
            dt (datetime): data a formatar (asúmise que xa está na zona horaria local)
            now (datetime): Data actual. Se se proporciona, a data devolta acurtarase en consecuencia:
                Non se devolve o ano se now está no mesmo ano que `dt`, non se devolve o mes
                se now está no mesmo mes que `dt`. Se `now` e `dt` son o mesmo día, devélvese 'hoxe'.
            use_24hour (bool): saída en formato de 24 horas/militar ou 12 horas
            use_ampm (bool): incluír o am/pm en formato de 12 horas
        Returns:
            (str): A cadea de data e hora formatada
    """
    now = now or now_local()
    time = nice_time_gl(dt, use_24hour=use_24hour, use_ampm=use_ampm)
    # the preposition "a" contracts with the article of the hour, RAG Normas
    # ortográficas e morfolóxicas (2012), 2.7.1: "á (a + a artigo; subst.)",
    # "ás (a + as artigo; subst.)" ("á unha", "ás catro")
    article, _, hour = time.partition(" ")
    if article in ("a", "as"):
        time = f"á{article[1:]} {hour}"
    else:
        time = f"a {time}"
    return f"{nice_date_gl(dt, now)} {time}"


def nice_date_gl(dt: datetime, now: datetime = None, include_weekday=True):
    """
    Formatea unha data nunha forma pronunciable.

    Por exemplo, xera 'martes, cinco de xuño de 2018'.

    Args:
        dt (datetime): data a formatar (asúmise que xa está na zona horaria local)
        now (datetime): Data actual. Se se proporciona, a data devolta acurtarase en consecuencia:
            Non se devolve o ano se now está no mesmo ano que `dt`, non se devolve o mes
            se now está no mesmo mes que `dt`. Se `now` e `dt` son o mesmo día, devélvese 'hoxe'.
        include_weekday (bool, optional): Whether to prepend the weekday name to the formatted date. Defaults to True.

    Returns:
        (str): A cadea de data formatada
    """
    day = pronounce_number(dt.day, lang="gl")
    if now is not None:
        nice = day
        if dt.date() == now.date():
            return "hoxe"
        if dt.date() == now.date() + timedelta(days=1):
            return "mañá"
        if dt.date() == now.date() - timedelta(days=1):
            return "onte"
        if dt.month != now.month or dt.year != now.year:
            nice = nice + " de " + nice_month_gl(dt)
        if dt.year != now.year:
            nice = nice + " de " + nice_year_gl(dt)
    else:
        nice = f"{day} de {nice_month_gl(dt)} de {nice_year_gl(dt)}"

    if include_weekday:
        weekday = nice_weekday_gl(dt)
        nice = f"{weekday}, {nice}"
    return nice


def nice_time_gl(dt, speech=True, use_24hour=False, use_ampm=False):
    """
    Formatea unha hora nun formato humano comprensible

    Por exemplo, xera 'cinco e media' para fala ou '5:30' para visualización en texto.

    Args:
        dt (datetime): data a formatar (asume que xa está na zona horaria local)
        speech (bool): formato para fala (True, por defecto) ou para visualización en texto (False)
        use_24hour (bool): saída en formato de 24 horas/militar ou en formato de 12 horas
        use_ampm (bool): incluír am/pm para o formato de 12 horas
    Returns:
        (str): A cadea de texto coa hora formatada
    """
    if use_24hour:
        # ex.: "03:01" ou "14:22"
        string = dt.strftime("%H:%M")
    else:
        if use_ampm:
            # ex.: "3:01 AM" ou "2:22 PM"
            string = dt.strftime("%I:%M %p")
        else:
            # ex.: "3:01" ou "2:22"
            string = dt.strftime("%I:%M")
        if string[0] == '0':
            string = string[1:]  # eliminar ceros á esquerda

    if not speech:
        return string

    # Xerar unha versión falada da hora
    speak = ""
    if use_24hour:
        if dt.hour == 1:
            speak += "a unha"
        else:
            speak += "as " + pronounce_number(dt.hour, lang="gl")

        if dt.minute < 10:
            speak += " cero " + pronounce_number(dt.minute, lang="gl")
        else:
            speak += " " + pronounce_number(dt.minute, lang="gl")

    else:
        if dt.minute == 35:
            minute = -25
            hour = dt.hour + 1
        elif dt.minute == 40:
            minute = -20
            hour = dt.hour + 1
        elif dt.minute == 45:
            minute = -15
            hour = dt.hour + 1
        elif dt.minute == 50:
            minute = -10
            hour = dt.hour + 1
        elif dt.minute == 55:
            minute = -5
            hour = dt.hour + 1
        else:
            minute = dt.minute
            hour = dt.hour

        if hour == 0 or hour == 12:
            speak += "as doce"
        elif hour == 1 or hour == 13:
            speak += "a unha"
        elif hour < 13:
            speak = "as " + pronounce_number(hour, lang="gl")
        else:
            speak = "as " + pronounce_number(hour - 12, lang="gl")

        if minute != 0:
            if minute == 15:
                speak += " e cuarto"
            elif minute == 30:
                speak += " e media"
            elif minute == -15:
                speak += " menos cuarto"
            else:
                if minute > 0:
                    speak += " e " + pronounce_number(minute, lang="gl")
                else:
                    speak += " " + pronounce_number(minute, lang="gl")

        if minute == 0 and not use_ampm:
            speak += " en punto"

        if use_ampm:
            if hour >= 0 and hour < 6:
                speak += " da madrugada"
            elif hour >= 6 and hour < 13:
                speak += " da mañá"
            elif hour >= 13 and hour < 21:
                speak += " da tarde"
            else:
                speak += " da noite"
    return speak
