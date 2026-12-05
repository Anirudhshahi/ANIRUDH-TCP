# ═══════════════════════════════════════════════════════════════
# bot_core.py — ANIRUDH  TCP BOT (100% FULL & FIXED - ENGLISH)
# Dev: anirudh
# ═══════════════════════════════════════════════════════════════

import asyncio, random, json, os, time, re
import extra_cmds
import aiohttp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

from xC4 import *
from xP import JoinSq, OpenCh, MsqSq, ExitSq
from byte import Encrypt_ID, encrypt_api
from Pb2 import DEcwHisPErMsG_pb2, sQ_pb2

import urllib3
import login_engine
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ═══════════════════════════════════════════════════════════════
# LIKE API CONFIG
# ═══════════════════════════════════════════════════════════════
API_KEY = os.getenv("API_KEY", "AVIKHAN@123").strip()
API_URL = os.getenv("API_URL", "https://www.silent-codex-api.shop/like").strip()

# ═══════════════════════════════════════════════════════════════
# CREDIT
# ═══════════════════════════════════════════════════════════════
CREDIT_NAME = "ANIRUDH"
CREDIT_DEV  = "Anirudh"
CREDIT_DC   = "anirudhshah_07"

# ═══════════════════════════════════════════════════════════════
# PATHS
# ═══════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EMOTES_PATH       = os.path.join(BASE_DIR, "emotes.json")
EMOTE_MENU_PATH   = os.path.join(BASE_DIR, "emote_menu.json")
SINGLE_EMOTE_PATH = os.path.join(BASE_DIR, "singele_emote.json")
SPAM_TARGETS_FILE = os.path.join(BASE_DIR, "spam_targets.json")

# ═══════════════════════════════════════════════════════════════
# GLOBALS
# ═══════════════════════════════════════════════════════════════
online_writer = None
whisper_writer = None
FULL_RESTART_REQUESTED = False
spam_running = False
bot_uid = None
ToKen = None
region = None
admin_uid = "GAME XODISAKYO"

pending_ghost_future = None
ghost_team_id = None
ghost_squad_code = None

spm_tasks = {}
ban_task = None
lw_running = False
lw_task = None
ban_running = False
ban_targets = set()
evo_cycle_running = False
evo_cycle_task = None
v_dance_task = None
freeze_running = False
freeze_task = None
fast_spam_running = False
fast_spam_task = None
custom_spam_running = False
custom_spam_task = None
msg_spam_running = False
msg_spam_task = None
mg_spam_task = None
reject_spam_running = False
reject_spam_task = None
emote_hijack = False
bot_enabled = True

EVO_IDS = [
    909000063, 909000075, 909040010, 909000081, 909039011,
    909045001, 909038012, 909042008, 909051003, 909035012,
    909000098, 909033002, 909037011, 909049010, 909041005,
    909038010, 909033001, 909035007, 909000090, 909000085,
    909000068
]

SINGLE_EMOTES_FALLBACK = {
    1: 909052010, 2: 909055012, 3: 909055011, 4: 909055010, 5: 909055009,
    6: 909055008, 7: 909055007, 8: 909055006, 9: 909055005, 10: 909055004,
    11: 909055003, 12: 909055002, 13: 909054020, 14: 909051011, 15: 909051015,
    16: 909051017, 17: 909051022, 18: 909054013, 19: 909054012, 20: 909054009,
    21: 909054020, 22: 909054017, 23: 909054002, 24: 909054003, 25: 909053011,
    26: 909053001, 27: 909052001, 28: 909052002, 29: 909052003, 30: 909052008,
    31: 909052005, 32: 909052004, 33: 909051015, 34: 909051011, 35: 909051010,
    36: 909000002, 37: 909000008, 38: 909000010, 39: 909000011, 40: 909000012,
    41: 909000014, 42: 909000014, 43: 909000015, 44: 909000020, 45: 909000070,
    46: 909000048, 47: 909034008, 48: 909033005, 49: 909042007, 50: 909051009,
    51: 909051007, 52: 909051006, 53: 909000130, 54: 909045005, 55: 909046004,
    56: 909042003, 57: 909042012, 58: 909046006, 59: 909046005, 60: 909045010,
    61: 909037006, 62: 909037001, 63: 909036010, 64: 909043010, 65: 909041013,
    66: 909042002, 67: 909041001, 68: 909042006, 69: 909053009, 70: 909051017,
    71: 909047003, 72: 909047009, 73: 909000101, 74: 909049013
}

# ═══════════════════════════════════════════════════════════════
# LOAD JSON FILES
# ═══════════════════════════════════════════════════════════════
GENERAL_EMOTES_MAP = {}
EMOTE_MAP = {}
EMOTE_MENU = {}
SINGLE_EMOTES_MAP = SINGLE_EMOTES_FALLBACK.copy()

try:
    with open(EMOTES_PATH, "r", encoding="utf-8") as _f:
        _emote_list = json.load(_f)
    GENERAL_EMOTES_MAP = {str(item["Number"]): int(item["Id"]) for item in _emote_list}
    EMOTE_MAP = {int(item["Number"]): int(item["Id"]) for item in _emote_list}
    print(f"✅ Loaded {len(GENERAL_EMOTES_MAP)} emotes from emotes.json")
except Exception as _e:
    print(f"❌ emotes.json load error: {_e}")

try:
    with open(SINGLE_EMOTE_PATH, "r", encoding="utf-8") as _f:
        _single_list = json.load(_f)
    for item in _single_list:
        SINGLE_EMOTES_MAP[int(item["Number"])] = int(item["Id"])
    print(f"✅ Loaded {len(SINGLE_EMOTES_MAP)} single emotes from singele_emote.json")
except Exception as _e:
    print(f"⚠️ singele_emote.json not loaded, using fallback: {_e}")

try:
    with open(EMOTE_MENU_PATH, "r", encoding="utf-8") as _f:
        EMOTE_MENU = json.load(_f)
    print(f"✅ Loaded emote_menu.json")
except Exception as _e:
    print(f"⚠️ emote_menu.json not loaded: {_e}")

NAME_EMOTES = {
    "ak": 909000063, "scar": 909000068, "mp40": 909000075,
    "m1014": 909000081, "xm8": 909000085, "famas": 909000090,
    "ump": 909000098, "m1887": 909035007, "woodpecker": 909042008,
    "groza": 909041005, "m4a1": 909033001, "thompson": 909038010,
    "g18": 909038012, "parafal": 909045001, "p90": 909049010,
    "m60": 909051003, "fist": 909037011, "ring": 909050009,
    "heart": 909038004, "love": 909000010, "dance": 909000027,
    "hello": 909000001, "hi": 909000001, "money": 909000129,
    "lol": 909000002, "sad": 909038005, "angry": 909000014,
    "chicken": 909000006, "dab": 909000005, "selfie": 909000040,
    "shower": 909051004, "flower": 909051002, "petals": 909051013,
}

for _n, _name in EMOTE_MENU.items():
    _eid = GENERAL_EMOTES_MAP.get(str(_n))
    if _eid and str(_name).strip():
        NAME_EMOTES.setdefault(str(_name).strip().lower().replace(" ", ""), int(_eid))

try:
    with open("alia_emotes.json", "r", encoding="utf-8") as _f:
        _alia = json.load(_f)
    _added = 0
    for _name, _eid in _alia.items():
        key = str(_name).strip().lower().replace(" ", "")
        if key and key not in NAME_EMOTES:
            NAME_EMOTES[key] = int(_eid)
            _added += 1
    print(f"✅ Loaded {_added} extra named emotes from alia_emotes.json")
except FileNotFoundError:
    pass
except Exception as e:
    print(f"❌ alia_emotes.json load error: {e}")

def get_menu_page(page, per_page=25):
    import math
    items = sorted(EMOTE_MENU.items(), key=lambda x: int(x[0]))
    total = max(1, math.ceil(len(items) / per_page))
    page = max(1, min(page, total))
    s = (page - 1) * per_page
    text = f"[B][C][00FFFF]🎭 EMOTE MENU  [FFD700]{page}/{total}\n[B][C][FFFFFF]──────────────────\n"
    for num, name in items[s:s + per_page]:
        text += f"[B][C][00FF00]{num} [FFFFFF]➤ [FFFF00]{name}\n"
    text += f"[B][C][FFFFFF]──────────────────\n[B][C][FF69B4]/menu{min(page + 1, total)} → next page"
    return text

async def emote_to_user_once(team_code, emote_number, target_uid, key, iv, region):
    emote_id = GENERAL_EMOTES_MAP.get(str(emote_number))
    if not emote_id:
        return False
    try:
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await JoinSq_original(team_code, key, iv))
        await asyncio.sleep(0.5)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await Emote_k(int(target_uid), int(emote_id), key, iv, region))
        await asyncio.sleep(0.5)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await ExiT(None, key, iv))
        return True
    except Exception as e:
        return False

# ═══════════════════════════════════════════════════════════════
# HELPERS & ENGLISH TRANSLATIONS
# ═══════════════════════════════════════════════════════════════
def load_spam_targets():
    if os.path.exists(SPAM_TARGETS_FILE):
        with open(SPAM_TARGETS_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_spam_targets():
    with open(SPAM_TARGETS_FILE, "w") as f:
        json.dump(list(spam_targets), f)

spam_targets = load_spam_targets()

def get_random_color():
    colors = [
        "[FF0000]", "[00FF00]", "[FFFF00]", "[00FFFF]", "[FF1493]", 
        "[FFD700]", "[FF4500]", "[1E90FF]", "[00FF7F]", "[DA70D6]", "[FFFFFF]"
    ]
    return random.choice(colors)

def get_random_avatar():
    return random.choice([902050001, 902050002, 902050003, 902039016, 902050004, 902047011, 902047010, 902049015, 902050006, 902049020])

def get_random_sticker():
    pack_id, start, end = random.choice([("1200000001", 1, 24), ("1200000004", 1, 15), ("1200000002", 1, 13)])
    return f"[1={pack_id}-{random.randint(start, end)}]"

def xMsGFixinG(n):
    return '🗿'.join(str(n)[i:i + 3] for i in range(0, len(str(n)), 3))

async def encrypt_packet(packet_hex, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(bytes.fromhex(packet_hex), AES.block_size)).hex()

# ═══════════════════════════════════════════════════════════════
# LIKE API FUNCTION
# ═══════════════════════════════════════════════════════════════
async def send_like_api(target_uid):
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{API_URL}?uid={target_uid}&key={API_KEY}"
            async with session.get(url, timeout=15) as resp:
                if resp.status == 200:
                    return True, "Likes sent successfully!"
                return False, f"API Error: HTTP {resp.status}"
    except Exception as e:
        return False, f"API Error: {str(e)}"

# ═══════════════════════════════════════════════════════════════
# AUTH & DECODE
# ═══════════════════════════════════════════════════════════════
def build_ob55_online_auth(account_uid, token, kts, key, iv):
    token_bytes = token.encode("utf-8")
    cipher = AES.new(key, AES.MODE_CBC, iv)
    enc_token = cipher.encrypt(pad(token_bytes, 16))
    opcode = bytes.fromhex("830c")
    uid_bytes = int(account_uid).to_bytes(8, byteorder="big")
    kts_bytes = int(kts).to_bytes(4, byteorder="big")
    len_bytes = len(enc_token).to_bytes(8, byteorder="big")
    return opcode + uid_bytes + kts_bytes + len_bytes + enc_token, enc_token

def create_auth_token_chat(account_id, jwt_token, timestamp, key, iv):
    try:
        K = bytes.fromhex(key) if isinstance(key, str) else key
        V = bytes.fromhex(iv) if isinstance(iv, str) else iv
        ct = AES.new(K, AES.MODE_CBC, V).encrypt(pad(jwt_token.encode('utf-8'), AES.block_size))
        return (bytes.fromhex('6d19') + int(account_id).to_bytes(8, 'big') + int(timestamp).to_bytes(4, 'big') + len(ct).to_bytes(4, 'big') + ct).hex()
    except: return None

async def cHTypE(H):
    return 'Squid' if not H else 'CLan' if H == 1 else 'PrivaTe'

async def DecodeWhisperMessage(hex_packet):
    proto = DEcwHisPErMsG_pb2.DecodeWhisper()
    proto.ParseFromString(bytes.fromhex(hex_packet))
    return proto

async def get_colorful_message(message_text, message_number):
    color_palette = ["FF0000", "FFFF00", "0000FF", "FF00FF", "00FFFF", "FFA500", "FF1493", "00FF7F", "7B68EE", "FF66CC", "00CED1", "FF69B4"]
    return f"[C][B][{color_palette[(message_number - 1) % len(color_palette)]}]{message_text}"

# ═══════════════════════════════════════════════════════════════
# PACKET BUILDERS
# ═══════════════════════════════════════════════════════════════
async def NewClanChatPacket(message_text, key, iv, clan_id=3102281341):
    my_uid = int(bot_uid) if bot_uid else 0
    fields = {1: my_uid, 2: 18, 4: 1, 5: {1: my_uid, 2: clan_id, 3: 1, 4: "ANIRUDH", 5: 1785944381, 7: 6, 9: {1: message_text, 4: 301, 8: "ANIRUDH", 13: '', 14: {1: my_uid}, 18: {1: my_uid, 3: 1, 4: ''}}, 10: 'ar', 13: {2: 1, 3: 1}, 14: '', 16: int(time.time() * 1000)}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)

async def SEndMsG(H, message, Uid, chat_id, key, iv):
    TypE = await cHTypE(H)
    if TypE == 'Squid': return await xSEndMsgsQ(message, chat_id, key, iv)
    elif TypE == 'CLan': return await NewClanChatPacket(message, key, iv, chat_id)
    elif TypE == 'PrivaTe': return await xSEndMsg(message, 2, Uid, Uid, key, iv)

async def SEndPacKeT(OnLinE, ChaT, TypE, PacKeT):
    if TypE == 'ChaT' and ChaT: whisper_writer.write(PacKeT); await whisper_writer.drain()
    elif TypE == 'OnLine': online_writer.write(PacKeT); await online_writer.drain()

async def safe_send_message(chat_type, message, uid, chat_id, key, iv, max_retries=3):
    for attempt in range(max_retries):
        try:
            packet = await SEndMsG(chat_type, message, uid, chat_id, key, iv)
            if packet: await SEndPacKeT(whisper_writer, online_writer, 'ChaT', packet); return True
        except Exception: pass
        await asyncio.sleep(0.5)
    return False

async def JoinSq_original(code, K, V):
    skinz = {1: 4, 2: {4: "\u0001\u0007\t\n\u000b\u0012\u0019 '", 5: str(code), 6: 6, 8: 1,
        9: {1: "08FFF3BE903F27DF0203110111110000006B0003006800169194106F13CF106E4676251411010404dfe9e8b5ca3ca4f96a3119c00000004f03060301cacfa16d",
            2: 130, 3: "tY_S\u0013\b\u0001M\u0002\u0000T\u0000\u0005\u000e\b\t\u0002\u0000\u0003U\u0003\u0001V\u000fR\u000e\tRQ\u0002\u0004\u0005US\u0003XS\u0005\u0001\u0002\u0011\u0001\u0002JuTAEN\u001e\u0002\u001c\u0002\u001f\u0013\b\u0003M\u001cDbz_Q@}p_QOgsC\u001dYVI\u0004UAAj_ga\u0004\u0012\u0000K\u001d\u0007_t\u0019b\bCx\u0002UeGat\u001fTTCBLER`\u0006\u0001\r\f\u0012\u0006\u0005N^^\u0002acH~r\u0004_\u0003RO|\u000bcd_@~`Rnqrgh\n\u0015\nL\\Nh\u0000~G\u000et\u0000eb]VQ\u0006t^F[ZIGxCdZD\u000b\u0011\u0002OA~LP@\u000fcSDyATQApaT^{|wa]\\\u0001E\u000f\u0013\nJfxve}\u0004J\u0003c{YL\u0007^^yDYQf\bhe\u0005_wg\r\u0010\u0007\bEHpX@||\u0002Z\\uTGyA\u0001JP\u0005t~VkTE\u0000J\\\u000b\u0013\nMr\u0018zTzK}qE]vnvwROuheYvwduvQ\r\u001a\u0005M\u0006z\u001dfXfzvHFc~dXUz}O\u001aB\u0005t\u0002i\u001co_\u0004\u0012\u0003\u0007J\u0006b\u0003\u000eqlfvbEstgu~wB\u0001v@`yI\u0002ZPx\f\u0014\u0003NR\u0002yBZvuD_cd\u0004q]lH]\u0007bD}pCe\t\u0004t\n",
            4: "w^_R", 6: 11, 7: "\u0014\u0004aqrg\u0015\u0013", 8: "1.132.1", 9: 3, 10: 2,
            11: "\u0003bbSQ6wxegh9qAdV2KyoVleA17yPmYF+yTnOrl+JMknmppeUBe5ZsiHueP2mZZ4KOs6b2Ail1S9z3qIeU9hGFZ2M6PP39/zjIc/RFVPAkgDagySswMVmYaPhkzU5IqNPow2843fyQUz9xI10NdMhl1WiI4Y6wCXBotiUS9wSgujQ4j0fWXUyklCxBWo8r27hyoGSVrPdTPXFMnJJpPRRFFmWqc3fWvMg+BNfxSRJOZRSrkzG0nNvSIJ4uZB2pqAlHIPEYx7bI6zsgwUVDiLZJKTUTyuCGbOd1DegDUFfazFesTG1LJknT5WhgzCsrBIy+f2l+LeJe5DW7wEwNaHambM7ECXcJcLIhB9kJJsW0tFvXkk3HSdcQ8N1K6wjSKWhpkW0kV8Zrjj0jkhS/7AZ6T9GJRIA827YDtTorBvbx1UkXjYrqYI1nSa2GaMexGnqlurc5DE3v1R+mUBI9GqmjEPgTSYVBxyeCdQMHaMXGtspAhvkiO84ToU87sP45pylDEfFOVoc/rcmdzWeqlYPsv6txKRtIHcb0cO+MoVShoU8ZUVRDF3znbqzVrscPIfplBaa79lwvQqzRubLl9XY="},
        11: {1: "IDC4", 2: 281, 3: "ME"}, 13: "fr", 16: "7OR\u0019", 20: "\b\u0015", 27: "\bH\u0010\u0003"}}
    return await GeneRaTePk((await CrEaTe_ProTo(skinz)).hex(), '0515', K, V)

async def MahirAccepted(uid, code, K, V, region):
    fields = {1: 4, 2: {1: int(uid), 3: int(uid), 4: "rYUW\u0017\t\u0007NR\u000f\u0005\u0004\\W\u0002\u000fV\u0004TPQ\u0003\u000f\u0005\u0004]\u0005\u000b\u0000\u0002W\u0005\r\nVY\u0004\u0007\u0007\u0007\u0017\u0001\bNQ\fS\u0005\u000e\u0006\f\u0005\rT\u0002\r\u0000TS\u0007U\u0004X\u0006RY\u0005\u0003\u0003SW\u0000\u000eQ\u0000^\u0014\u0003\u0004JXS\u000f\u0000g{gqfePblEZJp{_xU\bmQW\f\u0007\u000f\u0015\u0007H\\U^CHXh@Ax`\u000f~\rPN~Nz\\\u001fr_ckPU\u000b\u0015\u0005\u0003Ekfp\u007fcY\u0001nWV\u0002\u0005azE~N\u0007HTg\u0007w}@\u0002{\t\u0013\u0001NeNP]DUf|]ugINs{\u0001\\rAgB_\u0004fA]\u0004\r\u001a\u0000HpOv\\\u0005|gS\u0019\\A\u007fWW\u0003\u007fTqFGi\u0004Qr\u0019dW\u0004\u0011\rD\u0002yeZ]A\u0016a\u0007Ungeg\u0007E\\P\u001b\u000b\u0004\u0005dd\ff\r\u000f\u0017\t\u000fNRyZd\u0012tZ\fe\u0007AGv\u007fw]{P\u001c\u007ff\u0005ZJK\u0004\u0005\u0014\u0001Jgq\u001frymsB\u0001\u000fd`\u001bj~[}\u0004SDZ|IxKB\u0000\n\u0011\u0002J^`tjYN\u0007WQdE[PQ\u0002_{VP`S\t\u007f\u001dP\n\u000f\u000f\u0015\u0004\u0004L{V\u0003@yP[rgJ{Hpk\u0001\u000bw\u0001Agt_\u0003HxPc\u000b\u0017\u0005E`y\ngWoy\u0006S{A\u001b``Y\u0002Xzw}dDWOKsg\t\u0013\u000eNf\u000e\\`\u0005AwJc\u0003BM\u0001^\u0000R\u0002Qoh]tbS~`G\r\u001a\u0004HibAQ\u000f^XNt~kDUWaeaNqcLQ]Py[G\u0004",
            8: 1, 9: {1: "08FBA33CFF105FDD02030A01111100000003000100020000B687046B0D6D2083467625141101030175a63c900e748c3f6a311e04000000ff00040202cacfa16d",
            2: 197, 3: "735154531406054a035305025a0e50560f5100040250020f5e0401520653000303505e0d520302501500064d705548424e1f051a001e12040a441d45677f5a56477574565e4f6274451d585849005a4f456d5b64670c1400496d017842740c670100040069536e72586c02016e657e566b524403081500044d0d515b637f757c19095c7c510b00417f565e5e066f5b584d6e02400a160e4d58496d0177400e750763605c575d0f7d5f475e5f4c407f4b60534b0b140549751e66407a4860726e44400e6103557e515c646f43577106077b60051b0f4b4e474e58457e4f615c01406000051e0361516e7b67614e040102540c1609004a0e40730f62517f446a135179507e706850547f7e7a67795553597c0a1206445b456640046265725c4d505d446d50737b7c42035970486370645e0b12034d506f5c7a1c554f574b0e765a0f0a7364505203477569456c6c420f0a1604014b647149136c186f795f5d78755e550e7842545e53747b08705f7f5d0a14004a08666b5a5b5f00045c7f5e584d72584262705f56055c61475564790515004b76514178587f52797a0f077a070953507d7f4d784f794f667b4256081b0e4a75627d4778417a06717574747c4c78557b4b7a0a697f0e714573600a",
            4: "{Y_R", 6: 13, 7: "1c6f017306741513", 8: "2.126.22", 9: 2, 10: 1,
            11: "036262535136784d584e38742b416456324b796f566c6537392f763672324d4773683377706379634f6b6b6f7447397934523930517432797246474c464c624c777a7747344d4d5257623146756d2b6556777a62597736743973492b787059612f55596e43465a59485235713348705830306c485a6f3632565145574e7145705866414c38734a754646575247386d376f5444566a4c484c576e714c52576f4e653236437a734c346a4144482b71694b55384d71476c5936546669544863716c487a345568463869396a365233366d49774b71746c36714f797568513854367945714b69742f45466d2b3636634b787649304f384d6c41385166454b6253467366477a2f30684e6a543873305369722f3962635a2f4679376c752f61632f366765704d415734566b442b36374f535756473665377a775a79312b797a42334b70632b7571782b577437414d39727761644439575765704570567849526d66654f5847627775787a68574b5664344c49586f415a364b387063647450627953575857455135706a542b653669365a2f6177444a3179356f774d5a534f64487262392b7877424a4d444f7848565a7a483372547a30314a316738517675466b656c3042433746473630683456427041494457487956684e794b4f5145507139467a4a6272686b316146306768766578512f6a2f484767426a5268675134645243372b477a5a687a2b77505967376454746f2b494d56363774642b54435653314234346b4148395a6d415872763758615941626477644e664f533170484875736b7336346f72463452534d3772656345417661484e61484854314c5545686e786a5a616d4d4f303d"},
            10: str(code), 11: {1: "IDC3", 2: 84, 3: "BD"}, 13: "en", 16: "374f5219",
            20: {1: 21}, 23: "a_1477547277882450725", 27: {1: 2, 2: 8}}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)

async def leave_channel_req(channel_id, channel_type, key, iv):
    fields = {1: 4, 2: {1: int(channel_id), 2: int(channel_type), 3: "en"}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '1215', key, iv)

async def SPamSqForSpm(Uid, K, V):
    same_value = random.choice([4096, 16384, 8192])
    fields = {1: 33, 2: {1: int(Uid), 2: "ME", 3: 1, 4: 1,
        5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]), 6: "ANIRUDH",
        7: 330, 8: 1000, 10: "ME",
        11: bytes([49,97,99,52,98,56,48,101,99,102,48,52,55,56,97,52,52,50,48,51,98,102,56,102,97,99,54,49,50,48,102,53]),
        12: 1, 13: int(Uid),
        14: {1: 2203434355, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
        16: 1, 17: 1, 18: 312, 19: 46, 23: bytes([16, 1, 24, 1]),
        24: await xBunnEr(), 26: "", 28: "",
        31: {1: 1, 2: same_value}, 32: same_value,
        34: {1: int(Uid), 2: 8, 3: bytes([15,6,21,8,10,11,19,12,17,4,14,20,7,2,1,5,16,3,13,18])}},
        10: "en", 13: {2: 1, 3: 1}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)

async def GhostPakcet(player_id, nm, secret_code, key, iv):
    fields = {1: 61, 2: {1: int(player_id), 2: {1: int(player_id), 2: 1159,
        3: f"[b][c]{get_random_color()}{nm}", 5: 12, 6: 999, 7: 1,
        8: {2: 1, 3: 1}, 9: 3}, 3: secret_code}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)

async def xBaNchaTxSkInZ(uidd, K, V):
    return await GeneRaTePk((await CrEaTe_ProTo({1: 3, 2: {1: int(uidd), 3: "fr", 4: "1750728024661459697_3qind8eeqs"}})).hex(), '1215', K, V)

async def send_sticker_packet(target_uid, chat_id, key, iv, nickname="An!rudh"):
    try:
        sticker_value = get_random_sticker()
        fields = {1: 1, 2: {1: int(target_uid), 2: int(chat_id),
            5: int(time.time()), 8: f'{{"StickerStr" : "{sticker_value}", "type":"Sticker"}}',
            9: {1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007,
                8: "An!rudh", 10: 1, 11: 66, 12: 66, 13: {1: 2},
                14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}},
            10: "en", 13: {2: 2, 3: 1}, 14: {}}}
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        return None

async def animation_packet(animation_id, key, iv):
    fields = {1: 88, 2: {1: {1: int(animation_id)}}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    pl = len(encrypted) // 2
    hl = format(pl, 'x')
    final = "051500" + "0" * (6 - len(hl)) + hl + encrypted
    return bytes.fromhex(final)

async def Look_Changer(bundle_id, key, iv, look_type=1, region="bd"):
    fields = {1: 88, 2: {1: {1: bundle_id, 2: look_type}, 2: 2}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if region.lower() == "ind": pt = "0514"
    elif region.lower() == "bd": pt = "0519"
    else: pt = "0515"
    if len(hl) == 2: h = f"{pt}000000"
    elif len(hl) == 3: h = f"{pt}00000"
    elif len(hl) == 4: h = f"{pt}0000"
    elif len(hl) == 5: h = f"{pt}000"
    else: h = f"{pt}000000"
    return bytes.fromhex(h + hl + encrypted)

async def Room_Spam(Uid, Rm, Nm, K, V):
    fields = {1: 78, 2: {1: int(Rm), 2: "ANIRUDH", 3: {2: 1, 3: 1},
        4: 330, 5: 6000, 6: 201, 10: get_random_avatar(), 11: int(Uid), 12: 1,
        15: {1: 1, 2: 32768}, 16: 32768,
        18: {1: 11481904755, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
        31: {1: 1, 2: 32768}, 32: 32768,
        34: {1: int(Uid), 2: 8, 3: bytes([15,6,21,8,10,11,19,12,17,4,14,20,7,2,1,5,16,3,13,18])}}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0e15', K, V)

async def banecipher(target_uid, key, iv):
    banner_text = ".\n.\n.\n[b][FF0000]ANIRUDH[00FF00] ⚡\n.\n.\n."
    fields = {1: 5, 2: {1: int(target_uid), 2: 1, 3: int(target_uid), 4: banner_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2: f = "0515000000"
    elif len(hl) == 3: f = "051500000"
    elif len(hl) == 4: f = "05150000"
    elif len(hl) == 5: f = "0515000"
    else: f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)

async def banecipher1(target_uid, key, iv):
    gay_text = ".\n.\n.\n[b][FF0000]ANIRUDH• ⚡[00FF00]\n.\n.\n."
    fields = {1: int(target_uid), 2: 5, 4: 50, 5: {1: int(target_uid), 2: gay_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2: f = "0515000000"
    elif len(hl) == 3: f = "051500000"
    elif len(hl) == 4: f = "05150000"
    elif len(hl) == 5: f = "0515000"
    else: f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)

async def convert_kyro_to_your_system(target_uid, chat_id, key, iv, nickname="An!rudh", title_id=None):
    try:
        if title_id is None:
            available_titles = [905090075, 904990072, 904990069, 905190079, 904090014, 904090015, 904090024, 904090025, 904090026, 904090027, 904990070, 904990071]
            title_id = random.choice(available_titles)
        fields = {1: 1, 2: {1: int(target_uid), 2: int(chat_id),
            5: int(time.time()),
            8: f'{{"TitleID":{title_id},"type":"Title"}}',
            9: {1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007, 8: "An!rudh", 10: 1, 11: 1, 13: {1: 2},
                14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}},
            10: "en", 13: {2: 2, 3: 1}, 14: {}}}
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        return None

async def xSEndMsgsQQ(Msg, id, K, V):
    fields = {1: id, 2: id, 4: Msg, 5: 1756580149, 7: 2, 8: 904990072,
        9: {1: "An!rudh", 2: get_random_avatar(), 4: 330, 5: 1001000001, 8: "An!rudh", 10: 1, 11: 1, 13: {1: 2},
            14: {1: 1158053040, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0015\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"}},
        10: "en", 13: {2: 2, 3: 1}}
    Pk = (await CrEaTe_ProTo(fields)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp='Uid') + Pk
    return await GeneRaTePk(Pk, '1201', K, V)

# ═══════════════════════════════════════════════════════════════
# LOOPS
# ═══════════════════════════════════════════════════════════════
async def spm_loop(uid, key, iv, interval=0.5):
    while True:
        try:
            if online_writer is not None:
                packet = await SPamSqForSpm(uid, key, iv)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', packet)
            else: await asyncio.sleep(1)
        except asyncio.CancelledError: break
        except Exception: pass
        await asyncio.sleep(interval)

async def ban_loop(key, iv, interval=0.5):
    global ban_running, ban_targets
    ban_running = True
    try:
        while ban_running:
            if online_writer is not None and ban_targets:
                for uid in list(ban_targets):
                    try:
                        ban_pkt = await xBaNchaTxSkInZ(uid, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', ban_pkt)
                    except Exception: pass
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        pass
    finally:
        ban_running = False

async def evo_gun_cycle(uids, evo_ids_list, key, iv, region):
    global evo_cycle_running
    cc = 0
    while evo_cycle_running:
        cc += 1
        for emote_id in evo_ids_list:
            if not evo_cycle_running: break
            for uid_str in uids:
                try:
                    H = await Emote_k(int(uid_str), int(emote_id), key, iv, region)
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                except Exception: pass
            if evo_cycle_running:
                for i in range(5):
                    if not evo_cycle_running: break
                    await asyncio.sleep(1)
        if evo_cycle_running: await asyncio.sleep(2)

async def fast_emote_spam(uids, emote_id, key, iv, region):
    global fast_spam_running
    count = 0
    while fast_spam_running and count < 25:
        for uid in uids:
            try:
                H = await Emote_k(int(uid), int(emote_id), key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            except Exception: pass
        count += 1
        await asyncio.sleep(0.1)

async def custom_emote_spam(uid, emote_id, times, key, iv, region):
    global custom_spam_running
    count = 0
    while custom_spam_running and count < times:
        try:
            H = await Emote_k(int(uid), int(emote_id), key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            count += 1
            await asyncio.sleep(0.1)
        except Exception: break

async def reject_spam_loop(target_uid, key, iv):
    global reject_spam_running
    count = 0
    while reject_spam_running and count < 150:
        try:
            p1 = await banecipher1(target_uid, key, iv)
            p2 = await banecipher(target_uid, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p1)
            await asyncio.sleep(0.1)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p2)
            count += 1
            await asyncio.sleep(0.2)
        except Exception: break
    return count

async def msg_spam_loop(message_text, times, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    while msg_spam_running and count < times:
        try:
            colorful = await get_colorful_message(message_text, count + 1)
            msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
            if msg_packet and whisper_writer:
                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                count += 1
                await asyncio.sleep(0.1)
        except Exception: break
    return count

async def send_wave_messages(message_text, repeats, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    total_cycles = 0
    while msg_spam_running and total_cycles < repeats:
        try:
            for i in range(1, len(message_text) + 1):
                if not msg_spam_running: break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            for i in range(len(message_text) - 1, 0, -1):
                if not msg_spam_running: break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            total_cycles += 1
        except Exception: break
    return count, total_cycles

async def freeze_emote_spam(uid, key, iv, region, chat_type, chat_id, sender_uid):
    global freeze_running
    FREEZE_EMOTES = [909052010, 909052010, 909052010]
    cycles = 0
    while freeze_running and cycles < 10:
        for emote_id in FREEZE_EMOTES:
            if not freeze_running: break
            try:
                emote_packet = await Emote_k(int(uid), emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet)
                await asyncio.sleep(0.1)
            except Exception: pass
        cycles += 1
        await asyncio.sleep(1)
    return cycles

# ═══════════════════════════════════════════════════════════════
# API CALLS
# ═══════════════════════════════════════════════════════════════
async def check_banned(player_id):
    try:
        url = f"https://ff.garena.com/api/antihack/check_banned?lang=en&uid={player_id}"
        headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10)", "Accept": "application/json", "referer": "https://ff.garena.com/en/support/", "x-requested-with": "B6FksShzIgjfrYImLpTsadjS86sddhFH"}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, ssl=False) as r:
                if r.status == 200: return True, await r.json()
                return False, f"Failed: {r.status}"
    except Exception as e: return False, f"Error: {str(e)}"

async def get_player_info(player_id):
    try:
        url = f"https://smt-info-api.vercel.app/info?uid={player_id}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, ssl=False, timeout=aiohttp.ClientTimeout(total=10)) as r:
                if r.status == 200: return True, await r.json()
                return False, f"HTTP {r.status}"
    except Exception as e: return False, str(e)

def format_player_info(data):
    if data.get("status") != "success":
        return [f"[B][C][FF0000]❌ API Error: {data.get('message', 'Unknown')}"]
    b = data.get("BasicInformation", {})
    a = data.get("ActivityInformation", {})
    g = data.get("GuildInformation", {})
    l = data.get("LeaderInformation", {})
    p = data.get("PetDetails", {})
    ban = data.get("BanStatus", "Unknown")

    p1 = f"""[B][C][{get_random_color()}] ═══ PLAYER INFO (1/3) ═══
[B][C][FFFFFF]👤 Name: [00FF00]{b.get('Name', 'N/A')}
[B][C][FFFFFF]🆔 UID: [FFFF00]{b.get('UID', 'N/A')}
[B][C][FFFFFF]🌍 Region: [FF69B4]{b.get('Region', 'N/A')}
[B][C][FFFFFF]📊 Level: [FFA500]{b.get('Level', 'N/A')}
[B][C][FFFFFF]❤️ Likes: [FF1493]{b.get('Likes', 'N/A')}
[B][C][FFFFFF]⚔️ BR Rank: [00FFFF]{a.get('BRRank', 'N/A')} ({a.get('BRPoints', 0)} pts)
[B][C][FFFFFF]🛡️ Ban Status: {ban}
[B][C][FFFFFF]📝 Bio: [D3D3D3]{b.get('Signature', 'N/A')}
[B][C][{get_random_color()}] ═════════════════════════"""

    p2 = f"""[B][C][{get_random_color()}] ═══ GUILD & LEADER (2/3) ═══
[B][C][FFFFFF]🏰 Guild Name: [00FF7F]{g.get('GuildName', 'No Guild')}
[B][C][FFFFFF]🆔 Guild ID: [FFFF00]{g.get('GuildID', '0')}
[B][C][FFFFFF]📈 Guild Level: [FFA500]{g.get('GuildLevel', '0')}
[B][C][FFFFFF]👥 Members: [FF69B4]{g.get('LiveMembers', 0)}/{g.get('MaxMembers', 0)}

[B][C][FFFFFF]👑 Leader Name: [00FFFF]{l.get('Name', 'N/A')}
[B][C][FFFFFF]🆔 Leader UID: [FFFF00]{l.get('UID', 'N/A')}
[B][C][FFFFFF]📊 Leader Lvl: [FFA500]{l.get('Level', 'N/A')}
[B][C][FFFFFF]⚔️ Leader BR: [00FF00]{l.get('BRRank', 'N/A')}
[B][C][{get_random_color()}] ═════════════════════════"""

    p3 = f"""[B][C][{get_random_color()}] ═══ ACTIVITY & EXTRA (3/3) ═══
[B][C][FFFFFF]🐾 Pet: [FF69B4]{p.get('PetNick', 'N/A')} (Lv {p.get('PetLevel', 0)})
[B][C][FFFFFF]🌟 Celebrity: [FFFF00]{b.get('CelebrityStatus', 'No')}
[B][C][FFFFFF]🏅 Honor Score: [00FF00]{b.get('HonorScore', 0)}
[B][C][FFFFFF]📅 Created: [D3D3D3]{a.get('CreatedAt', 'N/A')}
[B][C][FFFFFF]⏰ Last Login: [D3D3D3]{a.get('LastLogin', 'N/A')}
[B][C][FFFFFF]🎖️ BP Badges: [FFA500]{a.get('CurrentBpBadges', 0)}
[B][C][FFFFFF]🆕 Recent OB: [00FFFF]{a.get('MostRecentOB', 'N/A')}

[B][C][{get_random_color()}] ✨ Powered by Anirudh"""
    return [p1, p2, p3]

def format_check_result(data):
    try: return f"[b][c]{get_random_color()} 🔍 BAN CHECK\n[b][c][FFFFFF]Type: {data.get('ban_type', 'Unknown')}\n[b][c][FFFFFF]Duration: {data.get('ban_duration', 'Unknown')}"
    except Exception as e: return f"[b][c]Error: {str(e)}"

# ═══════════════════════════════════════════════════════════════
# TCP ONLINE HANDLER
# ═══════════════════════════════════════════════════════════════
async def TcPOnLine(ip, port, key, iv, AutHToKen, reconnect_delay=0.5):
    global online_writer, whisper_writer, region, pending_ghost_future, ghost_team_id, ghost_squad_code, emote_hijack, bot_uid
    while True:
        if FULL_RESTART_REQUESTED:
            return
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            online_writer = writer
            token_bytes = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            writer.write(token_bytes); await writer.drain()
            print(f"✅ ONLINE connected to {ip}:{port}")
            while not FULL_RESTART_REQUESTED:
                try:
                    data = await asyncio.wait_for(reader.read(9999), timeout=5)
                except asyncio.TimeoutError:
                    continue
                if not data: break
                hex_data = data.hex()
                if not hex_data.startswith("0500"): continue
                if emote_hijack and bot_uid:
                    asyncio.create_task(detect_and_hijack_emote(hex_data, key, iv, int(bot_uid), region))
                try: packet_json = json.loads(await DeCode_PackEt(hex_data[10:]))
                except Exception: continue
                try:
                    if ('5' in packet_json and 'data' in packet_json['5'] and '1' in packet_json['5']['data'] and '8' in packet_json['5']['data']):
                        owner = packet_json['5']['data']['1']['data']
                        code = packet_json['5']['data']['8']['data']
                        chat_code = None
                        try: chat_code = packet_json['5']['data']['17']['data']
                        except: pass
                        
                        join_pkt = await MahirAccepted(owner, code, key, iv, region)
                        if join_pkt and online_writer: await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_pkt)
                        
                        await asyncio.sleep(2)
                        
                        if chat_code:
                            asyncio.create_task(bot_squad_join_event(owner, key, iv, region, chat_code))
                except Exception: pass
                try:
                    uid_g = packet_json['5']['data']['1']['data']
                    chat_code = packet_json['5']['data']['17']['data']
                    squad_code = packet_json['5']['data']['31']['data']
                    if uid_g is not None:
                        INV_JOIN = await AutH_Chat(3, uid_g, chat_code, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', INV_JOIN)
                except Exception: pass
                try:
                    if pending_ghost_future and not pending_ghost_future.done():
                        f5 = packet_json.get('5', {}).get('data', {})
                        if '31' in f5: ghost_squad_code = f5['31'].get('data')
                        if '1' in f5: ghost_team_id = f5['1'].get('data')
                        if ghost_team_id and ghost_squad_code: pending_ghost_future.set_result(True)
                except Exception: pass
                try:
                    if packet_json.get('4', {}).get('data') == 8:
                        f5 = packet_json.get('5', {}).get('data', {})
                        if f5.get('2', {}).get('data') == 5:
                            chat_code = f5.get('17', {}).get('data')
                            if chat_code is not None:
                                LeAvE = await leave_channel_req(chat_code, 3, key, iv)
                                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', LeAvE)
                except Exception: pass
            writer.close(); await writer.wait_closed(); online_writer = None
        except Exception as e:
            print(f"Online error: {ip}:{port} - {e}")
            online_writer = None
        await asyncio.sleep(reconnect_delay)

# ═══════════════════════════════════════════════════════════════
# NEW HELP MENU (MERGING 62 PHOTO COMMANDS + 300 OLD COMMANDS)
# ═══════════════════════════════════════════════════════════════
BOT_BRAND = "Anirudh"

def get_help_pages():
    # 1. The exact 62 commands from the photo
    base_cmds = [
        ("Get Likes", "/like [uid]"),
        ("Group Limit", "/3 /5 /6"),
        ("Player Info", "/info [uid]"),
        ("Check Ban", "/check [uid]"),
        ("Player Invite", "/inv [uid]"),
        ("Msg Spam", "/ms [msg]"),
        ("Unlock 5v5", "/snd [uid]"),
        ("Admin", "/admin"),
        ("Join Team", "/join [TeamCode]"),
        ("Leave Group", "/exit"),
        ("Req Spam", "/spam [uid]"),
        ("Kick Player", "/kick [uid]"),
        ("Lag Calive", "/lag [TeamCode]"),
        ("Join Req Spam", "/spam_join [uid]"),
        ("Attack Group", "/attack [TeamCode]"),
        ("Force Start", "/start [TeamCode]"),
        ("Times Emote", "/p [uid] [emote] [count]"),
        ("Add Bot Friend", "/add [uid]"),
        ("Remove Friend", "/remove [uid]"),
        ("Player Status", "/status [uid]"),
        ("Add Ghost in Team", "/ghost [TeamCode]"),
        ("Bundle", "/bundle"),
        ("EVO Cycle", "/evos [uid]"),
        ("Stop Evo Cycle", "/sevos"),
        ("Emote Play", "/play [uid] [1-410]"),
        ("Emote Command", "/emote [UID1] [UID2] [TeamCode] [EmoteNumber]"),
        ("EVO Emote", "/evo [UID1] [UID2] [EmoteNumber]"),
        ("Play Emote (ID)", "/e [UID1] [UID2] [EmoteID]"),
        ("Fast Play", "/fast [UID1] [UID2] [EmoteID]"),
        ("CL Badge Join", "/s1 [uid]"),
        ("V Badge Join", "/s2 [uid]"),
        ("Mdr Badge Join", "/s3 [uid]"),
        ("Old V Badge Join", "/s4 [uid]"),
        ("Pro Badge Join", "/s5 [uid]"),
        ("All Badge Join", "/spam [uid]"),
        ("Gali Friend", "/gali [name]"),
        ("Private Message", "/dm [msg]"),
        ("Equip Bundle", "/bundle [name]"),
        ("Admin Mode On", "/adon"),
        ("Admin Mode Off", "/adoff"),
        ("On Bot", "/on"),
        ("Off Bot", "/off"),
        ("Block User", "/block [uid]"),
        ("Unblock User", "/unblock [uid]"),
        ("Set Bundle", "/bundle [name]"),
        ("Lag Team", "/lag [TeamCode]"),
        ("Attack Team", "/attack [TeamCode]"),
        ("Level Up Bot", "/lw [TeamCode]"),
        ("Stop Level Up Bot", "/stop"),
        ("Bundle Spam", "/bb_lag [TeamCode]"),
        ("TCP Store", "/store"),
        ("Spam Invite", "/spm_inv [uid]"),
        ("Spam Friend Requests", "/spam_req [uid]"),
        ("Spam Join Requests", "/spam_join [uid]"),
        ("Play Emote Self", "/e [emote]"),
        ("Play Emote Player", "/e [uid] [emote]"),
        ("Play Emote Without Bot", "/me [TeamCode] [emote]"),
        ("Player Emote Without Bot", "/me [tc] [uid] [emote]"),
        ("Evo Cycle Self", "@evos"),
        ("Evo Cycle Player", "@evos [uid]"),
        ("Stop Evo Cycle", "@sevos")
    ]
    
    # 2. Pull the 300+ old commands from extra_cmds.py
    extra_cmds_list = []
    try:
        import extra_cmds
        for item in extra_cmds.catalog():
            extra_cmds_list.append((item['desc'], item['cmd']))
    except:
        pass
        
    all_cmds = base_cmds + extra_cmds_list
    
    # 3. Format pages (10 commands per page, alternating Red and Green)
    pages = []
    per_page = 10
    total = len(all_cmds)
    
    for i in range(0, total, per_page):
        chunk = all_cmds[i:i+per_page]
        page_text = ""
        for j, (desc, cmd) in enumerate(chunk):
            num = i + j + 1
            color = "[FF0000]" if num % 2 != 0 else "[00FF00]"
            page_text += f"[b][c]{color}{num:02d}. {desc} [FFFFFF]{cmd}\n"
        
        pages.append(page_text.strip())
        
    return pages

# ═══════════════════════════════════════════════════════════════
# ENGLISH COMMAND DATA
# ═══════════════════════════════════════════════════════════════
JOKES = [
    "Teacher: Why didn't you do your homework?\nStudent: Because I was sleepy.\nTeacher: What about during the day?\nStudent: I was sleepy then too!",
    "Wife: Honey, am I beautiful or is your mom?\nHusband: Both of you are beautiful.\nWife: Tell the truth!\nHusband: The truth is always bitter!",
    "A man goes to the doctor.\nMan: Doctor, I have a problem where I forget everything.\nDoctor: When did it start?\nMan: When did what start?",
    "Friend 1: I will start my diet tomorrow.\nFriend 2: Why tomorrow?\nFriend 1: Today I have to finish all the food in the fridge.\nFriend 2: Then your diet will never start!"
]

RIDDLES = [
    ("The more you take, the more you leave behind. What am I?", "Footsteps"),
    ("Round hunxa Tara anda Haina k ho?", "Tero bau KO geda"),
    ("Lamo hunxa Tara kera Haina k ho?", "Lado"),
    ("Xirne Bela straight niskine Bela bend k ho?", "Safety pin"),
    ("Haat le hallaunu parxa seto niskinxa k ho?", "Curd ko theki"),
    ("Jati xirayo teti thulo huncha k ho?", "hole"),
    ("What has hands but can't clap?", "A clock")
]

GALI_LIST = [
    "RANDI KO BAN", "VELEY!", "C0ND0M FUTNU KO NATIJA !", 
    "AAIMAI MUJI!", "KHELNA SIK BOT MUJI!",
    "KHATEY MUJI!", "GAME DELETE HANDEY VELEY!"
]

PRAISE_LIST = [
    "KASTO DAMI TIMI TA", "TIMIBTA 10/10 BADDIE!", "KASTO DAMI GAMEPLAY OI USE TA HANDENAU NI?", 
    "AMBOOO K HANXA HCKR HORA?", "Your gameplay is legendary!", "You are unstoppable!"
]

# ═══════════════════════════════════════════════════════════════
# TCP CHAT HANDLER
# ═══════════════════════════════════════════════════════════════
async def TcPChaT(ip, port, AutHToKen, key, iv, ready_event, region, reconnect_delay=0.5):
    global whisper_writer, online_writer, spm_tasks, ToKen, bot_uid, bot_enabled, emote_hijack, v_dance_task
    global spam_targets, evo_cycle_running, evo_cycle_task, ban_task, ban_running, ban_targets
    global fast_spam_running, fast_spam_task, custom_spam_running, custom_spam_task
    global msg_spam_running, msg_spam_task, mg_spam_task
    global reject_spam_running, reject_spam_task, freeze_running, freeze_task
    global FULL_RESTART_REQUESTED

    print(f"📡 {region} → TCP CHAT connecting...")
    while True:
        if FULL_RESTART_REQUESTED:
            return
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            whisper_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            whisper_writer.write(bytes_payload); await whisper_writer.drain()
            ready_event.set()
            print(f"✅ CHAT connected to {ip}:{port}")

            for tgt in spam_targets:
                if tgt not in spm_tasks or spm_tasks[tgt].done():
                    spm_tasks[tgt] = asyncio.create_task(spm_loop(tgt, key, iv))

            while not FULL_RESTART_REQUESTED:
                try:
                    data = await asyncio.wait_for(reader.read(9999), timeout=5)
                except asyncio.TimeoutError:
                    continue
                if not data: break
                if not data.hex().startswith("120000"): continue
                try:
                    response = await DecodeWhisperMessage(data.hex()[10:])
                    uid = response.Data.uid
                    chat_id = response.Data.Chat_ID
                    XX = response.Data.chat_type
                    inPuTMsG = response.Data.msg.lower()
                except Exception: continue

                command_text = inPuTMsG.strip()
                command = command_text.split()[0].split("@")[0].lower() if command_text else ""

                if not bot_enabled and command not in ("/on", "/admin", "/help", "anrdh", "help"): continue

                # ═══════════════════════════════════════════════
                # /help, /admin (BOT INFO + WELCOME + 300+ COMMANDS)
                # ═══════════════════════════════════════════════
                if command in ("/help", "help", "/anrdh", "anrdh", "/admin", "admin"):
                    info_msg = """[b][c][00FFFF]╔════════════════════════╗
[b][c][FFD700]       BOT INFO
[b][c][00FFFF]╠════════════════════════╣
[b][c][FFFFFF] Developer :: [FF1493]AnirudhBEST
[b][c][FFFFFF] Status    :: [00FF00]ONLINE
[b][c][FFFFFF] Version   :: [00FFFF]ENHANCED V2
[b][c][00FFFF]╚════════════════════════╝"""
                    await safe_send_message(XX, info_msg, uid, chat_id, key, iv)
                    await asyncio.sleep(1.5)

                    welcome_msg = """[b][c][FFD700]╔════════════════════════╗
[b][c][00FFFF] Hey User Welcome To
[b][c][FF1493] Anirudh's BOT
[b][c][FFD700]╚════════════════════════╝"""
                    await safe_send_message(XX, welcome_msg, uid, chat_id, key, iv)
                    await asyncio.sleep(1.5)

                    try:
                        greet_emote = await Emote_k(int(uid), 909000010, key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', greet_emote)
                    except Exception: pass
                    
                    _pages = get_help_pages()
                    _arg = command_text.split()[1] if len(command_text.split()) > 1 else ""
                    if _arg.isdigit() and 1 <= int(_arg) <= len(_pages): 
                        _pages = [_pages[int(_arg) - 1]]
                    
                    for i, page_text in enumerate(_pages):
                        try: 
                            await safe_send_message(XX, page_text, uid, chat_id, key, iv)
                        except Exception: pass
                        await asyncio.sleep(2.5)

                # ═══════════════════════════════════════════════
                # /on /off
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/on':
                    if str(uid) != admin_uid: await safe_send_message(XX, f"[B][C][FF0000]❌ Only admin can use /on", uid, chat_id, key, iv)
                    else: bot_enabled = True; await safe_send_message(XX, f"[B][C][00FF00]✅ Bot is now ON", uid, chat_id, key, iv)
                elif inPuTMsG.strip() == '/off':
                    if str(uid) != admin_uid: await safe_send_message(XX, f"[B][C][FF0000]❌ Only admin can use /off", uid, chat_id, key, iv)
                    else: bot_enabled = False; await safe_send_message(XX, f"[B][C][FF0000]⛔ Bot is now OFF", uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # /like API
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/like '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        target_like = parts[1]
                        await safe_send_message(XX, f"[B][C][FFFF00]⏳ Sending likes to {target_like}...", uid, chat_id, key, iv)
                        success, result = await send_like_api(target_like)
                        if success:
                            await safe_send_message(XX, f"[B][C][00FF00]✅ Likes sent successfully to {target_like}!", uid, chat_id, key, iv)
                        else:
                            await safe_send_message(XX, f"[B][C][FF0000]❌ Failed: {result}", uid, chat_id, key, iv)
                    else:
                        await safe_send_message(XX, "[B][C][FF0000]Usage: /like <uid>", uid, chat_id, key, iv)

                elif (_xmsg := extra_cmds.handle(command_text)) is not None:
                    await safe_send_message(XX, _xmsg, uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # ENGLISH JOKE
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/joke':
                    joke = random.choice(BANGLA_JOKES)
                    c1 = get_random_color()
                    c2 = get_random_color()
                    joke_msg = f"""[B][C][{c1}]━━━━━━━━━━━━━━━━━━
[{c1}]┃  [FFFFFF]😂 JOKE  [{c1}]┃
[{c1}]━━━━━━━━━━━━━━━━━━

[{c2}]{joke}

[{c1}]━━━━━━━━━━━━━━━━━━
[FFD700]🔮 Powered By [FFFF00]Anirudh [FF69B4]➤ /joke
[{c1}]━━━━━━━━━━━━━━━━━━"""
                    await safe_send_message(XX, joke_msg, uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # ENGLISH RIDDLE
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() in ('/riddles'):
                    q, ans = random.choice(RIDDLES)
                    await safe_send_message(XX, f"[B][C][FFA500]🧩 RIDDLE 🧩\n[B][C][FFFFFF]{q}\n[B][C][00FFFF]⏳ Answer in 20 seconds...", uid, chat_id, key, iv)
                    async def _riddles_answer(_XX=XX, _uid=uid, _cid=chat_id, _ans=ans):
                        await asyncio.sleep(20)
                        await safe_send_message(_XX, f"[B][C][00FF00]✅ Answer: [FFFF00]{_ans}", _uid, _cid, key, iv)
                    asyncio.create_task(_riddles_answer())

                # ═══════════════════════════════════════════════
                # ENGLISH ROAST / GALI
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/gali ') or inPuTMsG.strip().startswith('/roast '):
                    name = inPuTMsG.strip().split(maxsplit=1)[1]
                    for g in GALI_LIST:
                        P = await SEndMsG(XX, f"[B][C][FF0000]{name} {g}", uid, chat_id, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                        await asyncio.sleep(1.5)
                    try:
                        taunt_emote = await Emote_k(int(uid), 909041014, key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', taunt_emote)
                    except Exception: pass

                # ═══════════════════════════════════════════════
                # ENGLISH PRAISE
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/praisa '):
                    name = inPuTMsG.strip()[8:].strip()
                    for p in PRAISE_LIST:
                        P = await SEndMsG(XX, f"[B][C][00FF00]{name} {p}", uid, chat_id, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                        await asyncio.sleep(0.8)

                # ═══════════════════════════════════════════════
                # OTHER CORE COMMANDS
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/evos'):
                    if evo_cycle_task and not evo_cycle_task.done():
                        evo_cycle_running = False; evo_cycle_task.cancel(); await asyncio.sleep(0.3)
                    evo_cycle_running = True
                    evo_cycle_task = asyncio.create_task(evo_gun_cycle([str(uid)], EVO_IDS, key, iv, region))
                    await safe_send_message(XX, f"[B][C][00FF00]✅ Evo cycle started", uid, chat_id, key, iv)
                elif inPuTMsG.strip() == '/sevos':
                    if evo_cycle_task and not evo_cycle_task.done():
                        evo_cycle_running = False; evo_cycle_task.cancel()
                        await safe_send_message(XX, f"[B][C][00FF00]✅ Evo cycle stopped", uid, chat_id, key, iv)

                elif inPuTMsG.startswith('/info '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        await safe_send_message(XX, f"[B][C][FFFF00]🔍 Fetching info for {parts[1]}...", uid, chat_id, key, iv)
                        ok, data = await get_player_info(parts[1])
                        if ok:
                            msgs = format_player_info(data)
                            for m in msgs:
                                P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                                await asyncio.sleep(2)
                        else:
                            await safe_send_message(XX, f"[B][C][FF0000]❌ {data}", uid, chat_id, key, iv)
                    else:
                        await safe_send_message(XX, f"[B][C][FF0000]Usage: /info <uid>", uid, chat_id, key, iv)

                elif inPuTMsG.strip().startswith('/check '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        ok, result = await check_banned(parts[1])
                        reply = format_check_result(result) if ok else f"[B][C][FF0000]❌ {result}"
                        P = await SEndMsG(XX, reply, uid, chat_id, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                    else: await safe_send_message(XX, f"[B][C][FF0000]Usage: /check <uid>", uid, chat_id, key, iv)

                elif inPuTMsG.strip().startswith('/join '):
                    try:
                        code = inPuTMsG.split('/join ')[1].strip()
                        EM = await JoinSq_original(code, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', EM)
                        await safe_send_message(XX, f"[B][C]{get_random_color()}\n✅ Joined squad: {code}", uid, chat_id, key, iv)
                    except Exception as e: pass

                elif inPuTMsG.startswith('/exit') or inPuTMsG.startswith('/leave'):
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await ExiT(uid, key, iv))
                    await safe_send_message(XX, f"[B][C]{get_random_color()}\n✅ Left squad", uid, chat_id, key, iv)

            writer.close(); await writer.wait_closed(); whisper_writer = None
        except Exception as e:
            print(f"Chat error: {ip}:{port} - {e}")
            whisper_writer = None
        await asyncio.sleep(reconnect_delay)