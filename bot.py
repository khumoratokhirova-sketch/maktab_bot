import asyncio
import random
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from config import ADMIN_ID, TOKEN
from matnlar import *

ID = 0
TIL = 1
ISM = 2
SINF = 3
TEL = 4
REKORD = 5

FOYDALANUVCHILAR = []
OYINLAR = []
VAZIFALAR = []
QIYINLIK_HOLATI = {}

USERS_FAYL = "users.txt"
VAZIFALAR_FAYL = "vazifalar.txt"


class Royxat(StatesGroup):
    ism = State()
    sinf = State()
    telefon = State()


class IsmOzgartirish(StatesGroup):
    ism = State()


class Kalkulyator(StatesGroup):
    misol = State()


class Adminga(StatesGroup):
    xabar = State()


def fayldan_yuklash():
    try:
        with open(USERS_FAYL, "r", encoding="utf-8") as f:
            for qator in f:
                qator = qator.strip()
                if qator != "":
                    qismlar = qator.split("|")
                    if len(qismlar) == 6:
                        FOYDALANUVCHILAR.append([
                            int(qismlar[0]),
                            int(qismlar[1]),
                            qismlar[2],
                            qismlar[3],
                            qismlar[4],
                            int(qismlar[5]),
                        ])
    except Exception:
        pass

    try:
        with open(VAZIFALAR_FAYL, "r", encoding="utf-8") as f:
            for qator in f:
                qator = qator.strip()
                if qator != "":
                    VAZIFALAR.append(qator)
    except Exception:
        pass


def faylga_saqlash():
    try:
        with open(USERS_FAYL, "w", encoding="utf-8") as f:
            for u in FOYDALANUVCHILAR:
                qator = (
                    str(u[ID]) + "|"
                    + str(u[TIL]) + "|"
                    + u[ISM].replace("|", " ") + "|"
                    + str(u[SINF]) + "|"
                    + str(u[TEL]) + "|"
                    + str(u[REKORD]) + "\n"
                )
                f.write(qator)
    except Exception:
        pass

    try:
        with open(VAZIFALAR_FAYL, "w", encoding="utf-8") as f:
            for v in VAZIFALAR:
                f.write(v.replace("\n", " ") + "\n")
    except Exception:
        pass


def topish(user_id):
    for u in FOYDALANUVCHILAR:
        if u[ID] == user_id:
            return u
    return None


def foydalanuvchi(user_id):
    u = topish(user_id)
    if u is None:
        u = [user_id, 0, "", "", "", 0]
        FOYDALANUVCHILAR.append(u)
        faylga_saqlash()
    return u


def royxatdan_otgan(user_id):
    u = topish(user_id)
    if u is None:
        return False
    if u[TEL] != "" and u[ISM] != "" and u[SINF] != "":
        return True
    return False


def ism_togri(matn):
    if matn is None:
        return False
    tozalangan = matn.strip()
    if len(tozalangan) < 2 or len(tozalangan) > 30:
        return False
    harflar = tozalangan.replace(" ", "")
    if harflar == "" or not harflar.isalpha():
        return False
    return True


def til_menyusi():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=TIL_TUGMALARI[0][0], callback_data="til_0"),
                InlineKeyboardButton(text=TIL_TUGMALARI[0][1], callback_data="til_1"),
                InlineKeyboardButton(text=TIL_TUGMALARI[0][2], callback_data="til_2"),
            ]
        ]
    )


def sinf_menyusi():
    qator1 = []
    qator2 = []
    for s in range(5, 12):
        tugma = InlineKeyboardButton(text=f"{s}-sinf", callback_data=f"sinf_{s}")
        if s <= 8:
            qator1.append(tugma)
        else:
            qator2.append(tugma)
    return InlineKeyboardMarkup(inline_keyboard=[qator1, qator2])


def telefon_menyusi(t):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=TELEFON_TUGMA[t], request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def asosiy_menyu(t):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=TUGMA_JADVAL[t]), KeyboardButton(text=TUGMA_VAZIFA[t])],
            [KeyboardButton(text=TUGMA_VIKTORINA[t]), KeyboardButton(text=TUGMA_REYTING[t])],
            [KeyboardButton(text=TUGMA_KALKULYATOR[t]), KeyboardButton(text=TUGMA_MASLAHAT[t])],
            [KeyboardButton(text=TUGMA_PROFIL[t]), KeyboardButton(text=TUGMA_SOZLAMALAR[t])],
            [KeyboardButton(text=TUGMA_ADMIN[t]), KeyboardButton(text=TUGMA_YORDAM[t])],
        ],
        resize_keyboard=True,
    )


def sozlama_inline_menyusi(t):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=TUGMA_TIL_OZGARTIRISH[t], callback_data="sozlama_til")],
            [InlineKeyboardButton(text=TUGMA_ISM_OZGARTIRISH[t], callback_data="sozlama_ism")],
        ]
    )


def jadval_inline_menyusi(t):
    qatorlar = []
    for i in range(0, 6, 2):
        qatorlar.append([
            InlineKeyboardButton(text=KUN_NOMLARI[i][t], callback_data=f"kun_{i}"),
            InlineKeyboardButton(text=KUN_NOMLARI[i + 1][t], callback_data=f"kun_{i + 1}"),
        ])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


def qiyinlik_inline_menyusi(t):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=OSON_TUGMA[t], callback_data="qiyinlik_oson"),
                InlineKeyboardButton(text=QIYIN_TUGMA[t], callback_data="qiyinlik_qiyin"),
            ]
        ]
    )


def oyin_topish(user_id):
    for o in OYINLAR:
        if o[0] == user_id:
            return o
    return None


def oyin_ochirish(user_id):
    yangi = []
    for o in OYINLAR:
        if o[0] != user_id:
            yangi.append(o)
    OYINLAR.clear()
    for o in yangi:
        OYINLAR.append(o)


def savol_yaratish(user_id):
    daraja = QIYINLIK_HOLATI.get(user_id, "oson")
    if daraja == "qiyin":
        a = random.randint(10, 50)
        b = random.randint(10, 50)
    else:
        a = random.randint(2, 10)
        b = random.randint(2, 10)

    amal = random.choice(["+", "-", "x"])
    if amal == "+":
        togri = a + b
    else:
        if amal == "-":
            togri = a - b
        else:
            togri = a * b

    variantlar = [togri]
    himoya = 0
    while len(variantlar) < 4 and himoya < 200:
        nomzod = togri + random.randint(-6, 6)
        if nomzod not in variantlar:
            variantlar.append(nomzod)
        himoya += 1

    while len(variantlar) < 4:
        nomzod = togri + len(variantlar) + 7
        if nomzod not in variantlar:
            variantlar.append(nomzod)

    random.shuffle(variantlar)

    tugmalar = []
    for v in variantlar:
        tugmalar.append(InlineKeyboardButton(text=str(v), callback_data=f"javob_{v}"))

    markup = InlineKeyboardMarkup(inline_keyboard=[tugmalar[:2], tugmalar[2:]])
    return togri, a, amal, b, markup


async def keyingi_savolni_yubor(message: Message, user_id: int, t: int):
    oyin = oyin_topish(user_id)
    if oyin is None:
        return

    oyin[1] += 1
    raqam = oyin[1]

    if raqam > 5:
        ball = oyin[2]
        u = foydalanuvchi(user_id)
        if ball > u[REKORD]:
            u[REKORD] = ball
            faylga_saqlash()
        oyin_ochirish(user_id)
        await message.answer(VIKTORINA_TUGADI[t].format(ball), reply_markup=asosiy_menyu(t))
        return

    togri, a, amal, b, markup = savol_yaratish(user_id)
    oyin[3] = togri
    await message.answer(SAVOL_MATNI[t].format(raqam, a, amal, b), reply_markup=markup)


def sonni_formatla(qiymat):
    if qiymat == int(qiymat):
        return str(int(qiymat))
    return str(round(qiymat, 6)).rstrip("0").rstrip(".")


dp = Dispatcher()


@dp.message(Command("bekor"))
async def bekor_qilish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    await state.clear()
    oyin_ochirish(message.from_user.id)
    if royxatdan_otgan(message.from_user.id):
        await message.answer(BEKOR_QILINDI[t], reply_markup=asosiy_menyu(t))
    else:
        await message.answer(BEKOR_QILINDI[t])


@dp.message(Command("help"))
@dp.message(F.text.in_(TUGMA_YORDAM))
async def yordam_berish(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if royxatdan_otgan(message.from_user.id):
        await message.answer(YORDAM_MATNI[t], reply_markup=asosiy_menyu(t))
    else:
        await message.answer(YORDAM_MATNI[t])


@dp.message(CommandStart())
async def start_bosildi(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if royxatdan_otgan(message.from_user.id):
        await message.answer(SALOM_MENYU[t].format(u[ISM]), reply_markup=asosiy_menyu(t))
    else:
        await message.answer(TIL_TANLASH[t], reply_markup=til_menyusi())


@dp.message(Command("til"))
async def til_buyrugi(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    await message.answer(TIL_TANLASH[u[TIL]], reply_markup=til_menyusi())


@dp.message(Command("profil"))
@dp.message(F.text.in_(TUGMA_PROFIL))
async def profil_korish(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return

    matn = PROFIL_MATNI[t].format(u[ISM], u[SINF], u[TEL], u[REKORD], TIL_NOMLARI[u[TIL]])
    await message.answer(matn, reply_markup=sozlama_inline_menyusi(t))


@dp.message(Command("vazifa"))
async def vazifa_qoshish(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
        return

    if command.args is None or command.args.strip() == "":
        await message.answer(VAZIFA_FORMAT_XATO[t])
        return

    VAZIFALAR.append(command.args.strip())
    faylga_saqlash()
    await message.answer(VAZIFA_QOSHILDI[t].format(len(VAZIFALAR)))


@dp.message(Command("tozala"))
async def vazifa_tozalash(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
        return

    VAZIFALAR.clear()
    faylga_saqlash()
    await message.answer(VAZIFA_TOZALANDI[t])


@dp.message(Command("statistika"))
async def statistika_korish(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
        return

    jami = len(FOYDALANUVCHILAR)
    royxat_soni = 0
    uz_soni = 0
    ru_soni = 0
    en_soni = 0

    for f_user in FOYDALANUVCHILAR:
        if royxatdan_otgan(f_user[ID]):
            royxat_soni += 1
        if f_user[TIL] == 0:
            uz_soni += 1
        else:
            if f_user[TIL] == 1:
                ru_soni += 1
            else:
                en_soni += 1

    matn = (
        f"📊 Jami: {jami}, Ro'yxatdan o'tgan: {royxat_soni}, "
        f"UZ {uz_soni} RU {ru_soni} GB {en_soni}, Vazifalar: {len(VAZIFALAR)}"
    )
    await message.answer(matn)


@dp.message(Command("elon"))
async def elon_yuborish(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
        return

    if command.args is None or command.args.strip() == "":
        await message.answer(ELON_FORMAT_XATO[t])
        return

    matn = command.args.strip()
    yuborildi = 0
    for f_user in FOYDALANUVCHILAR:
        if royxatdan_otgan(f_user[ID]):
            try:
                await message.bot.send_message(f_user[ID], matn)
                yuborildi += 1
            except Exception:
                pass

    await message.answer(ELON_YAKUNI[t].format(yuborildi))


@dp.message(Royxat.ism, F.text)
async def royxat_ism_kiritish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if ism_togri(message.text):
        u[ISM] = message.text.strip()
        faylga_saqlash()
        await state.set_state(Royxat.sinf)
        await message.answer(SINF_SORASH[t], reply_markup=sinf_menyusi())
    else:
        await message.answer(ISM_XATO[t])


@dp.message(Royxat.ism)
async def royxat_ism_matn_emas(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(MATN_EMAS_XATO[u[TIL]])


@dp.message(Royxat.telefon, F.contact)
async def royxat_telefon_olish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    kontakt = message.contact
    if kontakt.user_id is not None and kontakt.user_id != message.from_user.id:
        await message.answer(BEGONA_KONTAKT[t], reply_markup=telefon_menyusi(t))
        return

    u[TEL] = kontakt.phone_number
    faylga_saqlash()
    await state.clear()
    await message.answer(ROYKHAT_BITDI[t])
    await message.answer(SALOM_MENYU[t].format(u[ISM]), reply_markup=asosiy_menyu(t))


@dp.message(Royxat.telefon)
async def royxat_telefon_xato(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    await message.answer(TELEFON_XATO[t], reply_markup=telefon_menyusi(t))


@dp.message(IsmOzgartirish.ism, F.text)
async def ism_ozgartirish_kiritish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if ism_togri(message.text):
        yangi_ism = message.text.strip()
        u[ISM] = yangi_ism
        faylga_saqlash()
        await state.clear()
        await message.answer(ISM_YANGILANDI[t].format(yangi_ism), reply_markup=asosiy_menyu(t))
    else:
        await message.answer(ISM_XATO[t])


@dp.message(IsmOzgartirish.ism)
async def ism_ozgartirish_matn_emas(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(MATN_EMAS_XATO[u[TIL]])


@dp.message(Adminga.xabar, F.text)
async def adminga_xabar_yuborish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    xabar_matni = message.text.strip()
    admin_xabari = f"Adminga: {u[ISM]} ({u[SINF]}-sinf, id {u[ID]}): {xabar_matni}"
    try:
        await message.bot.send_message(ADMIN_ID, admin_xabari)
    except Exception:
        pass
    await state.clear()
    await message.answer(ADMIN_XABAR_YUBORILDI[t], reply_markup=asosiy_menyu(t))


@dp.message(Adminga.xabar)
async def adminga_xabar_matn_emas(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(MATN_EMAS_XATO[u[TIL]])


@dp.message(F.text.in_(TUGMA_JADVAL))
async def dars_jadvali_ochish(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return
    await message.answer(JADVAL_TANLASH[t], reply_markup=jadval_inline_menyusi(t))


@dp.message(F.text.in_(TUGMA_VAZIFA))
async def uy_vazifasi_korish(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return

    if len(VAZIFALAR) == 0:
        await message.answer(VAZIFA_YOQ[t])
    else:
        qatorlar = []
        idx = 1
        for v in VAZIFALAR:
            qatorlar.append(f"{idx}. {v}")
            idx += 1
        await message.answer(VAZIFA_BOSHI[t].format("\n".join(qatorlar)))


@dp.message(F.text.in_(TUGMA_VIKTORINA))
async def viktorina_boshlash(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return

    await message.answer(QIYINLIK_TANLASH[t], reply_markup=qiyinlik_inline_menyusi(t))


@dp.message(F.text.in_(TUGMA_REYTING))
async def reyting_korish(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return

    nomzodlar = []
    for f_user in FOYDALANUVCHILAR:
        if royxatdan_otgan(f_user[ID]) and f_user[REKORD] > 0:
            nomzodlar.append([f_user[ISM], f_user[SINF], f_user[REKORD]])

    if len(nomzodlar) == 0:
        await message.answer(REYTING_BOSH[t])
        return

    saralangan = []
    while len(saralangan) < 5 and len(nomzodlar) > 0:
        eng_katta_idx = 0
        i = 1
        while i < len(nomzodlar):
            if nomzodlar[i][2] > nomzodlar[eng_katta_idx][2]:
                eng_katta_idx = i
            i += 1
        saralangan.append(nomzodlar[eng_katta_idx])
        nomzodlar.remove(nomzodlar[eng_katta_idx])

    satrlar = []
    orin = 1
    for item in saralangan:
        satrlar.append(f"{orin}. {item[0]} ({item[1]}-sinf) — {item[2]}")
        orin += 1

    await message.answer(REYTING_SARLAVHA[t].format("\n".join(satrlar)))


@dp.message(F.text.in_(TUGMA_KALKULYATOR))
async def kalkulyator_yoqish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return
    await state.set_state(Kalkulyator.misol)
    await message.answer(KALKULYATOR_BOSHLASH[t])


@dp.message(F.text.in_(TUGMA_MASLAHAT))
async def kun_maslahati(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return
    tanlangan = random.choice(MASLAHATLAR)
    await message.answer(tanlangan[t])


@dp.message(F.text.in_(TUGMA_SOZLAMALAR))
async def sozlamalar_ochish(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return
    await message.answer(SOZLAMA_SARLAVHA[t], reply_markup=sozlama_inline_menyusi(t))


@dp.message(F.text.in_(TUGMA_ADMIN))
async def adminga_yozish_boshlash(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(message.from_user.id):
        await message.answer(AVVAL_ROYKHAT[t])
        return
    await state.set_state(Adminga.xabar)
    await message.answer(ADMIN_XABAR_SORASH[t])


@dp.message(Kalkulyator.misol, F.text)
async def kalkulyator_hisoblash(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    qismlar = message.text.strip().split()
    if len(qismlar) != 3:
        await message.answer(KALKULYATOR_FORMAT[t])
        return

    try:
        son1 = float(qismlar[0])
        amal = qismlar[1]
        son2 = float(qismlar[2])
    except Exception:
        await message.answer(KALKULYATOR_FORMAT[t])
        return

    if amal == "+":
        natija = son1 + son2
    else:
        if amal == "-":
            natija = son1 - son2
        else:
            if amal == "*":
                natija = son1 * son2
            else:
                if amal == "/":
                    if son2 == 0:
                        await message.answer(NOLGA_BOLISH[t])
                        return
                    natija = son1 / son2
                else:
                    await message.answer(KALKULYATOR_FORMAT[t])
                    return

    ifoda = f"{sonni_formatla(son1)} {amal} {sonni_formatla(son2)} = {sonni_formatla(natija)}"
    await message.answer(f"🧮 {ifoda}")


@dp.message()
async def tushunarsiz_xabar(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if royxatdan_otgan(message.from_user.id):
        await message.answer(TUSHUNMADIM[t], reply_markup=asosiy_menyu(t))
    else:
        await message.answer(TUSHUNMADIM[t])


@dp.callback_query(F.data.startswith("til_"))
async def til_tanlash_callback(callback: CallbackQuery, state: FSMContext):
    yangi_til = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    u[TIL] = yangi_til
    faylga_saqlash()
    await callback.answer()
    await callback.message.edit_text(TIL_SAQLANDI[yangi_til])

    if royxatdan_otgan(callback.from_user.id):
        await state.clear()
        await callback.message.answer(
            SALOM_MENYU[yangi_til].format(u[ISM]),
            reply_markup=asosiy_menyu(yangi_til),
        )
    else:
        await state.set_state(Royxat.ism)
        await callback.message.answer(ISM_SORASH[yangi_til])


@dp.callback_query(F.data.startswith("sinf_"))
async def sinf_tanlash_callback(callback: CallbackQuery, state: FSMContext):
    sinf_raqami = callback.data.split("_")[1]
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    u[SINF] = sinf_raqami
    faylga_saqlash()
    await callback.answer()
    await state.set_state(Royxat.telefon)
    await callback.message.answer(TELEFON_SORASH[t], reply_markup=telefon_menyusi(t))


@dp.callback_query(F.data == "sozlama_til")
async def sozlama_til_callback(callback: CallbackQuery):
    u = foydalanuvchi(callback.from_user.id)
    await callback.answer()
    await callback.message.answer(TIL_TANLASH[u[TIL]], reply_markup=til_menyusi())


@dp.callback_query(F.data == "sozlama_ism")
async def sozlama_ism_callback(callback: CallbackQuery, state: FSMContext):
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    await callback.answer()
    await state.set_state(IsmOzgartirish.ism)
    await callback.message.answer(ISM_SORASH[t])


@dp.callback_query(F.data.startswith("kun_"))
async def kun_jadvali_callback(callback: CallbackQuery):
    kun_indeks = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    await callback.answer()
    matn = JADVAL_KUNLARI[t][kun_indeks]
    await callback.message.edit_text(matn, reply_markup=jadval_inline_menyusi(t))


@dp.callback_query(F.data.startswith("qiyinlik_"))
async def qiyinlik_tanlash_callback(callback: CallbackQuery):
    daraja = callback.data.split("_")[1]
    user_id = callback.from_user.id
    u = foydalanuvchi(user_id)
    t = u[TIL]
    QIYINLIK_HOLATI[user_id] = daraja
    oyin_ochirish(user_id)
    OYINLAR.append([user_id, 0, 0, 0])
    await callback.answer()
    await keyingi_savolni_yubor(callback.message, user_id, t)


@dp.callback_query(F.data.startswith("javob_"))
async def viktorina_javob_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    u = foydalanuvchi(user_id)
    t = u[TIL]
    oyin = oyin_topish(user_id)
    if oyin is None:
        await callback.answer()
        return

    tanlangan_son = int(callback.data.split("_")[1])
    togri_son = oyin[3]
    await callback.answer()

    if tanlangan_son == togri_son:
        oyin[2] += 1
        javob_xabari = JAVOB_TOGRI[t]
    else:
        javob_xabari = JAVOB_NOTOGRI[t].format(togri_son)

    await callback.message.edit_text(f"{callback.message.text}\n{javob_xabari}")
    await keyingi_savolni_yubor(callback.message, user_id, t)


async def main():
    fayldan_yuklash()
    bot = Bot(token=TOKEN)
    await bot.set_my_commands([
        BotCommand(command="start", description="Botni ishga tushirish"),
        BotCommand(command="til", description="Tilni o'zgartirish"),
        BotCommand(command="profil", description="Profilni ko'rish"),
        BotCommand(command="bekor", description="Amalni bekor qilish"),
        BotCommand(command="help", description="Yordam"),
    ])
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())