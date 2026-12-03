"""Italian 12-hour time phrase and the legacy nice_time.

The cardinal clock, the date and the year are written by chronologia.
Sources for the 12-hour phrase:

Half and quarter. Crusca, consulenza 48 ("Mezzo / mezza"), quoting Della
Valle and Patota: "Come preferite. Potete usare la forma le tre e mezzo [...]
oppure le tre e mezza, sottintendendo ora". This module says "mezza". Treccani, "quarto":
"manca un q. alle dieci o sono le dieci meno un q."; so the quarter before the
hour is "meno un quarto" and the quarter after is "e un quarto".

Midnight and noon. Treccani, "mezzogiorno": "è m. in punto; [...] è m. e un
quarto"; Treccani, "mezzanotte": "è m., m. in punto; m. e mezzo"; Crusca, consulenza
2968 ("Ci vediamo alla mezza"): "mezzanotte e mezza (0.30)". In a
12-hour reading with the day period, 00:00 reads "mezzanotte", 12:00
"mezzogiorno", and the hours after them keep the word: "mezzogiorno e un
quarto", "mezzanotte e mezza". The 24-hour reading keeps the numbers.

Day periods in 12-hour speech. Unicode CLDR 49, supplemental
dayPeriods.xml, the rules for "it": midnight at 00:00, noon at 12:00, night1
from 00:00 before 06:00, morning1 from 06:00 before 12:00, afternoon1 from
12:00 before 18:00, evening1 from 18:00 before 24:00. The format names in
it.xml, as Babel 2.18 resolves them: "di notte", "di mattina", "del
pomeriggio", "di sera", "mezzanotte", "mezzogiorno". Treccani, "ora": "di
mattina", "del pomeriggio", "di sera". The period is the one of the moment
itself, also when the phrase names the next hour ("sei meno un quarto del
pomeriggio" at 17:45).
"""
from typing import Optional

from ovos_number_parser import pronounce_number


def _hour_it(hour: int) -> str:
    """An hour on its own: "una" for 1, else the cardinal ("zero", "ventuno")."""
    return "una" if hour == 1 else pronounce_number(hour, lang="it")


def _day_period_it(hour: int) -> str:
    """The CLDR day period of an hour (see the module docstring)."""
    if hour < 6:
        return "di notte"
    if hour < 12:
        return "di mattina"
    if hour < 18:
        return "del pomeriggio"
    return "di sera"


def spoken_time_it(hour: int, minute: int, second: Optional[int] = None,
                   clock: str = "24h", style: str = "digits",
                   period: bool = False) -> Optional[str]:
    """The 12-hour conversational reading, "due e mezza del pomeriggio", or
    None for any other form (chronologia writes the other forms)."""
    if style != "phrase" or clock != "12h" or second is not None:
        return None
    named = period and minute == 0 and hour in (0, 12)
    if named:
        return "mezzanotte" if hour == 0 else "mezzogiorno"
    # a quarter before the hour names the next hour
    base = hour % 12 or 12 if minute != 45 else (hour + 1) % 12 or 12
    base_hour = hour if minute != 45 else (hour + 1) % 24
    if period and base_hour in (0, 12):
        word = "mezzanotte" if base_hour == 0 else "mezzogiorno"
        period = False
    else:
        word = _hour_it(base)
    if minute == 0:
        speak = word
    elif minute == 15:
        speak = f"{word} e un quarto"
    elif minute == 30:
        speak = f"{word} e mezza"
    elif minute == 45:
        speak = f"{word} meno un quarto"
    else:
        speak = f"{word} e {pronounce_number(minute, lang='it')}"
    if period:
        speak += " " + _day_period_it(hour)
    return speak


def nice_time_it(dt, speech=True, use_24hour=False, use_ampm=False):
    """
    Format a time to a comfortable human format
    adapted to italian fron en version

    For example, generate 'cinque e trenta' for speech or '5:30' for
    text display.

    Args:
        dt (datetime): date to format (assumes already in local timezone)
        speech (bool): format for speech (default/True) or display (False)=Fal
        use_24hour (bool): output in 24-hour/military or 12-hour format
        use_ampm (bool): include the am/pm for 12-hour format
    Returns:
        (str): The formatted time string
    """
    if use_24hour:
        # e.g. "03:01" or "14:22"
        string = dt.strftime("%H:%M")
    else:
        if use_ampm:
            # e.g. "3:01 AM" or "2:22 PM"
            string = dt.strftime("%I:%M %p")
        else:
            # e.g. "3:01" or "2:22"
            string = dt.strftime("%I:%M")
        if string[0] == '0':
            string = string[1:]  # strip leading zeros

    if not speech:
        return string

    # Generate a speakable version of the time
    if use_24hour:
        speak = ""
        # Either "zero 8 zerozero" o "13 zerozero"
        if string[0:2] == '00':
            speak += "zerozero"
        elif string[0] == '0':
            speak += pronounce_number(int(string[0]), lang="it") + " "
            if int(string[1]) == 1:
                speak = "una"
            else:
                speak += pronounce_number(int(string[1]), lang="it")
        else:
            speak = pronounce_number(int(string[0:2]), lang="it")

        # in italian  "13 e 25"
        speak += " e "

        if string[3:5] == '00':
            speak += "zerozero"
        else:
            if string[3] == '0':
                speak += pronounce_number(0, lang="it") + " "
                speak += pronounce_number(int(string[4]), lang="it")
            else:
                speak += pronounce_number(int(string[3:5]), lang="it")
        return speak
    else:
        if dt.hour == 0 and dt.minute == 0:
            return "mezzanotte"
        if dt.hour == 12 and dt.minute == 0:
            return "mezzogiorno"
        # TODO: "10 e un quarto", "4 e tre quarti" and ot her idiomatic times

        if dt.hour == 0:
            speak = "mezzanotte"
        elif dt.hour == 1 or dt.hour == 13:
            speak = "una"
        elif dt.hour > 13:  # era minore
            speak = pronounce_number(dt.hour - 12, lang="it")
        else:
            speak = pronounce_number(dt.hour, lang="it")

        speak += " e"
        if dt.minute == 0:
            speak = speak[:-2]
            if not use_ampm:
                speak += " in punto"
        elif dt.minute == 15:
            speak += " un quarto"
        elif dt.minute == 45:
            speak += " tre quarti"
        else:
            if dt.minute < 10:
                speak += " zero"
            speak += " " + pronounce_number(dt.minute, lang="it")

        if use_ampm:

            if dt.hour < 4:
                speak.strip()
            elif dt.hour > 20:
                speak += " della notte"
            elif dt.hour > 17:
                speak += " della sera"
            elif dt.hour > 12:
                speak += " del pomeriggio"
            else:
                speak += " della mattina"

        return speak
