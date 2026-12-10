import struct
import discord
from discord.ext import commands
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kurisu import Kurisu

ALLOWED_EXTENSIONS = ('.bin')
MAX_FILE_SIZE = 0x450  # AFE2 maximum size as of now.
FATAL_MAGIC = (b"AFE2", b"AFE1", b"AFE0")
EXPECTED_X28_CANARY = 0xA55AF00DDEADCAFE

PARSER_ERRORS = {
    "data_length_error": "`Input file too small.`",
    "struct_unpack_error": "`Struct unpack failed.`"
}

ERROR_DESCRIPTION = {
    # emuMMC Results politely borrowed from here: https://github.com/m4xw/emuMMC/blob/develop/source/utils/fatal.h#L21-L40.
    0x000: "InitMMC (emuMMC)",
    0x001: "InitSD (emuMMC)",
    0x002: "InvalidAccessor (emuMMC)",
    0x003: "ReadNoAccessor (emuMMC)",
    0x004: "WriteNoAccessor (emuMMC)",
    0x005: "IoMappingLegacy (emuMMC)",
    0x006: "UnknownVersion (emuMMC)",
    0x007: "BadResult (emuMMC)",
    0x008: "GetConfig (emuMMC)",
    0x009: "OpenAccessor (emuMMC)",
    0x00A: "CloseAccessor (emuMMC)",
    0x00B: "IoMapping (emuMMC)",
    0x00C: "FatfsMount (emuMMC)",
    0x00D: "FatfsFileOpen (emuMMC)",
    0x00E: "FatfsMemExhaustion (emuMMC)",
    0x00F: "InvalidEnum (emuMMC)",

    # Atmosphere results politely borrowed from here: https://github.com/Atmosphere-NX/Atmosphere/blob/master/fusee/program/source/fusee_display.cpp#L175-L200.
    0x100: "Instruction Abort",
    0x101: "Data Abort",
    0x102: "PC Misalignment",
    0x103: "SP Misalignment",
    0x104: "Trap",
    0x106: "SError",
    0x301: "Bad SVC",
    0xF00: "Kernel Panic",
    0xFFD: "Stack Overflow",
    0xFFE: "std::abort() Called",
}

PROGRAM_ID_NAME: dict[int, str] = {
    # Ninty Sysmodules
    0x0100000000000000: "fs",
    0x0100000000000001: "ldr",
    0x0100000000000002: "ncm",
    0x0100000000000003: "pm",
    0x0100000000000004: "sm",
    0x0100000000000005: "boot",
    0x0100000000000006: "usb",
    0x0100000000000007: "tma/htc",
    0x0100000000000008: "boot2",
    0x0100000000000009: "settings",
    0x010000000000000A: "bus",
    0x010000000000000B: "bluetooth",
    0x010000000000000C: "bcat",
    0x010000000000000D: "dmnt",                # Re-implemented by some homebrew
    0x010000000000000E: "friends",
    0x010000000000000F: "nifm",
    0x0100000000000010: "ptm",
    # 0x0100000000000011: "shell",             # Not currently present on retail
    0x0100000000000012: "bsdsocket",
    0x0100000000000013: "hid",
    0x0100000000000014: "audio",
    0x0100000000000015: "logmanager",
    0x0100000000000016: "wlan",
    # 0x0100000000000017: "cs",                # Not currently present on retail
    0x0100000000000018: "ldn",
    0x0100000000000019: "nvservices",
    0x010000000000001A: "pcv",
    0x010000000000001B: "capmtp",
    0x010000000000001C: "nvnflinger",
    0x010000000000001D: "pcie",
    0x010000000000001E: "account",
    0x010000000000001F: "ns",
    0x0100000000000020: "nfc",
    0x0100000000000021: "psc",
    0x0100000000000022: "capsrv",
    0x0100000000000023: "am",
    0x0100000000000024: "ssl",
    0x0100000000000025: "nim",
    # 0x0100000000000026: "cec",               # Not currently present on retail
    # 0x0100000000000027: "tspm",              # Not currently present on retail
    0x0100000000000028: "spl",
    0x0100000000000029: "lbl",
    0x010000000000002A: "btm",
    0x010000000000002B: "erpt",
    # 0x010000000000002C: "time",              # Not currently present on retail
    0x010000000000002D: "vi",
    0x010000000000002E: "pctl",
    0x010000000000002F: "npns",
    0x0100000000000030: "eupld",
    0x0100000000000031: "glue",
    0x0100000000000032: "eclct",
    0x0100000000000033: "es",
    0x0100000000000034: "fatal",
    0x0100000000000035: "grc",
    0x0100000000000036: "creport",
    0x0100000000000037: "ro",
    # 0x0100000000000038: "profiler",          # Not currently present on retail
    0x0100000000000039: "sdb",
    0x010000000000003A: "migration",
    0x010000000000003B: "jit",
    0x010000000000003C: "jpegdec",
    0x010000000000003D: "safemode",
    0x010000000000003E: "olsc",
    # 0x010000000000003F: "dt",                # Not currently present on retail
    # 0x0100000000000040: "nd",                # Not currently present on retail
    0x0100000000000041: "ngct",
    0x0100000000000042: "pgl",
    # 0x0100000000000043: "?",                 # Not currently present on retail
    # 0x0100000000000044: "?",                 # Not currently present on retail
    0x0100000000000045: "omm",
    0x0100000000000046: "eth",
    # 0x0100000000000047: "?",                 # Not currently present on retail
    # 0x0100000000000048: "?",                 # Not currently present on retail
    # 0x0100000000000049: "?",                 # Not currently present on retail
    # 0x010000000000004A: "?",                 # Not currently present on retail
    # 0x010000000000004B: "?",                 # Not currently present on retail
    # 0x010000000000004C: "?",                 # Not currently present on retail
    # 0x010000000000004D: "?",                 # Not currently present on retail
    # 0x010000000000004E: "?",                 # Not currently present on retail
    # 0x010000000000004F: "?",                 # Not currently present on retail
    0x0100000000000050: "ngc",
    # 0x0100000000000051: "dmgr",              # Not currently present on retail
    0x010000000000D609: "dmnt.gen2",           # Reimplemented by some homebrew

    # Ninty Applets
    0x0100000000001000: "qlaunch",
    0x0100000000001001: "auth",
    0x0100000000001002: "cabinet",
    0x0100000000001003: "controller",
    0x0100000000001004: "dataErase",
    0x0100000000001005: "error",               # The error *errored???*
    0x0100000000001006: "netConnect",
    0x0100000000001007: "playerSelect",
    0x0100000000001008: "swkbd",
    0x0100000000001009: "miiEdit",
    0x010000000000100A: "libAppletWeb",
    0x010000000000100B: "libAppletShop",
    0x010000000000100C: "overlayDisp",
    0x010000000000100D: "photoViewer",
    # 0x010000000000100E: "set",               # Not currently present on retail
    0x010000000000100F: "LibAppletOff",
    0x0100000000001010: "LibAppletLns",
    0x0100000000001011: "LibAppletAuth",
    0x0100000000001012: "starter",
    0x0100000000001013: "myPage",
    # 0x0100000000001014: "PlayReport",        # Not currently present on retail
    0x0100000000001015: "maintenance",
    # 0x0100000000001016: "?",                 # Not real program
    # 0x0100000000001017: "?",                 # Not real program
    # 0x0100000000001018: "?",                 # Not real program
    # 0x0100000000001019: "?",                 # Not real program
    # 0x010000000000101A: "gift",              # Not currently present on retail
    # 0x010000000000101B: "DummyECApplet",     # Not currently present on retail
    # 0x010000000000101C: "userMigration",     # Not currently present on retail
    # 0x010000000000101D: "EncounterSys",      # Not currently present on retail
    # 0x010000000000101E: "?",                 # Not real program
    # 0x010000000000101F: "?",                 # Not real program
    # 0x0100000000001020: "story",             # Not currently present on retail
    # 0x0100000000001021: "?",                 # Not real program
    # 0x0100000000001022: "?",                 # Not real program
    # 0x0100000000001023: "?",                 # Not real program
    # 0x0100000000001024: "?",                 # Not real program
    # 0x0100000000001025: "?",                 # Not real program
    # 0x0100000000001026: "?",                 # Not real program
    # 0x0100000000001027: "?",                 # Not real program
    # 0x0100000000001028: "?",                 # Not real program
    # 0x0100000000001029: "?",                 # Not real program
    # 0x010000000000102A: "?",                 # Not real program
    # 0x010000000000102B: "?",                 # Not real program
    # 0x010000000000102C: "?",                 # Not real program
    # 0x010000000000102D: "?",                 # Not real program
    # 0x010000000000102E: "?",                 # Not real program
    # 0x010000000000102F: "?",                 # Not real program
    # 0x0100000000001030: "?",                 # Not real program
    # 0x0100000000001031: "?",                 # Not real program
    # 0x0100000000001032: "?",                 # Not real program
    # 0x0100000000001033: "?",                 # Not real program
    # 0x0100000000001034: "?",                 # Not real program
    # 0x0100000000001035: "?",                 # Unused pid?
    # 0x0100000000001036: "?",                 # Unused pid?
    # 0x0100000000001037: "?",                 # Not real program
    # 0x0100000000001038: "sample",            # Not currently present on retail
    # 0x0100000000001039: "?",                 # Unused pid?
    # 0x010000000000103A: "?",                 # Unused pid?
    # 0x010000000000103B: "?",                 # Unused pid?
    # 0x010000000000103C: "?",                 # Not real program
    # 0x010000000000103D: "?",                 # Not real program
    # 0x010000000000103E: "?",                 # Not real program
    # 0x010000000000103F: "?",                 # Unused pid?
    # 0x0100000000001040: "?",                 # Unused pid?
    # 0x0100000000001041: "?",                 # Unused pid?
    0x0100000000001042: "systemWeb",
    0x0100000000001043: "openWeb",
    # 0x0100000000001044: "?",                 # Unused pid?
    # 0x0100000000001045: "?",                 # Unused pid?
    # 0x0100000000001046: "?",                 # Unused pid?
    # 0x0100000000001047: "?",                 # Unused pid?
    0x0100000000001048: "splay",
    # 0x0100000000001FFF: "EndOceanProgramId", # Last valid pid

    # Homebrew Sysmodules
    0x0000000000000123: "sysHaze",
    0x0000000000534C56: "SaltyNX",
    0x0066666669999999: "sys-modulethatcrashestheconsolewhenitturnson",
    0x00FF0000000002AA: "BootSoundNX",
    0x00FF000053484101: "switch-ha-sysmodule",
    0x00FF000053484102: "switch-ha-overlay-loader",
    0x00FF0000636C6BF2: "nx-reader",
    0x00FF0000636C6BFF: "sys-clk",
    0x00FF00006D7470FF: "mtp-server-nx",
    0x00FF0000A53BB665: "SysDVR",
    0x00FF0000B378D640: "NX-FanControl",
    0x00FF007468656D65: "ThemeSysmodule",
    0x00FF747765616BFF: "switch-sys-tweak",
    0x0100000000000052: "switch-nfp-mitm",
    0x0100000000000081: "nx-btred",
    0x0100000000000352: "emuiibo",
    0x0100000000000464: "SwitchPresence",
    0x0100000000000523: "aoc-mitm",
    0x0100000000000895: "sys-notif-led",
    0x0100000000000901: "OJDS-NX",
    0x0100000000000BED: "vax",
    0x0100000000000BEF: "fsp-usb",
    0x0100000000000C20: "switch-frame-tap",
    0x0100000000000CAB: "nx-TAS",
    0x0100000000000DAD: "nx_overlay",
    0x0100000000000F12: "Fizeau",
    0x0100000000000FAF: "hid-mitm",
    0x0100000000006480: "twili",
    0x0100000000007200: "ilia",
    0x010000000000B1C0: "mcp-server",
    0x010000000000BD00: "MissionControl",
    0x010000000000C235: "Freebird",
    0x010000000000C236: "PNGShot",
    0x010000000000F00F: "dvdnx",
    0x010000000000FFAB: "usb-mitm",
    0x01000000001ED1ED: "maydel",
    0x0100000000251020: "sys-Notification",
    0x0100000000504843: "PhantomCtrl",
    0x0100000000C0FFEE: "pad-macro",
    0x010041544d530000: "ams.mitm",
    0x0107330726762000: "sys-rgb",
    0x0532232232232000: "NX-input-recorder",
    0x054e4f4558454000: "noexs",
    0x2200000000000100: "SplitNX",
    0x3120000000000092: "SwitchRPC",
    0x4100000000000324: "sys-http",
    0x4100000002025924: "sys-KeyX",
    0x4200000000000000: "sys-tune",
    0x420000000000000B: "sys-patch",
    0x420000000000000C: "snapback",
    0x420000000000000E: "sys-ftpd",
    0x420000000000000F: "SlideNX",
    0x4200000000000010: "ldn_mitm",
    0x42000000000000A0: "sys-dock",
    0x420000000000011B: "ftpsrv",
    0x4200000000000666: "network_mitm",
    0x4200000000000811: "bitmap-printer",
    0x4200000000000BA6: "BTSounds",
    0x4200000000000BAC: "SwiTAS",
    0x4200000000000FFF: "sys-triplayer",
    0x4200000000003103: "NSParentalControl",
    0x4200000000004150: "sys-autopilot",
    0x4200000000021371: "displayflipper",
    0x420000000005C09E: "sys-scope",
    0x420000000007E51A: "nx-ovlloader",
    0x420000000007E51B: "nx-ovlreloader",
    0x4200000000474442: "sys-gdbstub",
    0x4200000000696969: "sys-logger",
    0x42000000162C63DA: "match-version-unlocker",
    0x4200000AF1E8DA89: "ControllerSaver",
    0x42000062616B6101: "sys-screenuploader",
    0x4200736372697074: "sys-script",
    0x4206900000000012: "sfdnsres_mitm",
    0x430000000000000A: "sys-netcheat",
    0x430000000000000B: "sys-botbase",
    0x430000000000000C: "sys-botbaseplus",
    0x43000000000000FF: "nxsh",
    0x4300000000000909: "NXGallery",
    0x430000000000ACDB: "sys-padlink",
    0x524850534F53454D: "MESOSPHR",
    0x5600000000000000: "NXCord",
    0x690000000000000D: "sys-con",
    0x6900000000000420: "fs-patch",
}


class AmsFatalParser(commands.Cog):
    """
    Automatically parse AMS Fatal Error reports.
    """
    def __init__(self, bot: 'Kurisu'):
        self.bot = bot

    @staticmethod
    # Does what it says on the tin
    def programid_to_name(program_id: int) -> str:
        name = PROGRAM_ID_NAME.get(program_id)
        if name:
            return f"{program_id:016X} ({name})"
        return f"{program_id:016X}"

    @staticmethod
    def result_to_code(result: int) -> str:
        """Convert result register to user comprehensible error code"""
        module = (result & 0x1FF) + 2000
        description = (result >> 9) & 0x3FFF
        return f"{module:04d}-{description:04d}"

    @staticmethod
    def format_addr(addr: int, module_base: int) -> str:
        """
        Im gonna be real with you this is one of those things that
        accidentally worked at 3am and I cant comprehend it anymore.
        """
        if module_base and addr >= module_base and (addr - module_base) < 0x10000000:
            return f"0x{addr:X} (Mod_Base + 0x{addr - module_base:X})"
        return f"0x{addr:X}"

    @staticmethod
    # Derive AMS Ver
    def prettify_afsr0(afsr0: int, magic: bytes) -> str:
        # Prior to AFE2, (and including in some cases), the AFSR0 field contained what was actually in the AFSR0 register. According to documentation, this register is implementation defined, and since atmosphere/HOS doesn't use it, it will read 0.
        if magic != b"AFE2" or afsr0 == 0:
            return "Unknown"
        major = (afsr0 >> 16) & 0xFF
        minor = (afsr0 >> 8) & 0xFF
        micro = afsr0 & 0xFF
        return f"{major}.{minor}.{micro}"

    @staticmethod
    # Derive HOS Ver
    def prettify_afsr1(afsr1: int, magic: bytes) -> str:
        # Prior to AFE2, (and including in some cases), the AFSR1 field contained what was actually in the AFSR1 register. According to documentation, this register is implementation defined, and since atmosphere/HOS doesn't use it, it will read 0.
        if magic != b"AFE2" or afsr1 == 0:
            return "Unknown"
        major = (afsr1 >> 24) & 0xFF
        minor = (afsr1 >> 16) & 0xFF
        micro = (afsr1 >> 8) & 0xFF
        # relstep = afsr1 & 0xFF # highkey only valid application is sdk
        return f"{major}.{minor}.{micro}"  # -{relstep}"

    @classmethod
    # "*this is where the fun begins~*"
    def parse_report(cls, data: bytes) -> dict | None:
        magic_bytes = data[0:4]
        if magic_bytes not in FATAL_MAGIC:
            return None

        if len(data) < 0x150:
            return {"parser_error": "data_length_error"}

        # Unpack data
        error_desc, program_id = struct.unpack_from("<IQ", data, 0x04)

        # Picking out a few registers
        gprs = struct.unpack_from("<32Q", data, 0x10)
        x0 = gprs[0]
        x28 = gprs[28]
        fp = gprs[29]
        lr = gprs[30]
        sp = gprs[31]
        is_x28_good = (x28 == EXPECTED_X28_CANARY)

        # Few more registers
        (
            pc,
            module_base,
            pstate,
            afsr0,
            afsr1,
            esr,
            far,
            report_id,
            stack_trace_size,
            stack_dump_size,
        ) = struct.unpack_from("<QQIIIIQQQQ", data, 0x110)

        # Derive stack trace
        trace_count = min(stack_trace_size, 0x20)
        try:
            raw_trace = struct.unpack_from(f"<{trace_count}Q", data, 0x150) if trace_count > 0 else ()
        except struct.error:
            return {"parser_error": "struct_unpack_error"}

        stack_trace = [
            f"[{i:02d}] {cls.format_addr(addr, module_base)}"
            for i, addr in enumerate(raw_trace)
            if addr != 0
        ]

        # Derive stack dump
        dump_len = min(stack_dump_size, 0x100)
        raw_dump = data[0x250:0x250 + dump_len]
        dump_lines = []
        for offset in range(0, len(raw_dump), 16):
            chunk = raw_dump[offset:offset + 16]
            hex_bytes = " ".join(f"{b:02X}" for b in chunk)
            dump_lines.append(f"{offset:02X}: {hex_bytes}")

        # Le error description
        desc_name = ERROR_DESCRIPTION.get(error_desc, "Unknown")
        is_emummc = error_desc < 0x010 and b'AFE1' in magic_bytes

        # To be used retrieved values
        return {
            "error_desc":       f"{desc_name} (0x{error_desc:04X})",
            "error_result":     f"0x{x0:04X} ({cls.result_to_code(x0)})",
            "program_id":       cls.programid_to_name(program_id),
            "ams_version":      cls.prettify_afsr0(afsr0, magic_bytes),
            "hos_version":      cls.prettify_afsr1(afsr1, magic_bytes),
            "report_id":        f"0x{report_id:X}",
            "far":              f"0x{far:X}",
            "module_base":      f"0x{module_base:X}",
            "pc":               cls.format_addr(pc, module_base),
            "lr":               cls.format_addr(lr, module_base),
            "fp":               f"0x{fp:X}",
            "sp":               f"0x{sp:X}",
            "pstate":           f"0x{pstate:X}",
            "esr":              f"0x{esr:X}",
            "x28":              f"0x{x28:X}",
            "is_x28_good":      is_x28_good,
            "stack_trace":      "\n".join(stack_trace) if stack_trace else "Empty",
            "stack_dump":       "\n".join(dump_lines) if dump_lines else "Empty",
            "is_emummc":        is_emummc,
            "parser_error":     None,
        }

    # "*this is where the (user visible) begins~*"
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # if a bot user conveniently tries to trip this
        if message.author.bot:
            return

        # Here we go
        for f in message.attachments:
            if f.filename.lower().startswith("report_") and f.filename.lower().endswith(ALLOWED_EXTENSIONS) and f.size <= MAX_FILE_SIZE:
                async with self.bot.session.get(f.url) as req:
                    if req.status != 200:
                        continue
                    file_bytes = await req.read()

                # Parse that bitch
                parsed = self.parse_report(file_bytes)
                if not parsed:
                    continue

                error_key = parsed.get("parser_error")
                if error_key:
                    error_embed = discord.Embed(
                        title="Oops.",
                        description="An error occurred processing this report.",
                        color=discord.Color.yellow()
                    )
                    reason = PARSER_ERRORS.get(error_key, "An unknown error occurred")
                    error_embed.add_field(name="Error:", value=reason, inline=True)
                    await message.reply(embed=error_embed)
                else:

                    if parsed['is_emummc']:
                        # Embed time
                        emummc_embed = discord.Embed(
                            title="Atmosphère (emuMMC) Fatal Error",
                            description=f"From file `{f.filename}`",
                            color=discord.Color.dark_red())

                        # Embed fields
                        emummc_embed.add_field(name="Error Desc", value=f"`{parsed['error_desc']}`", inline=True)
                        await message.reply(embed=emummc_embed)

                    else:
                        # Embed time
                        normal_embed = discord.Embed(
                            title="Atmosphère Fatal Error",
                            description=f"From file `{f.filename}`",
                            color=discord.Color.red())

                        # Embed fields
                        normal_embed.add_field(name="Program ID", value=f"`{parsed['program_id']}`", inline=True)
                        normal_embed.add_field(name="Error Code", value=f"`{parsed['error_result']}`", inline=True)
                        normal_embed.add_field(name="Report ID", value=f"`{parsed['report_id']}`", inline=True)
                        normal_embed.add_field(name="Error Desc", value=f"`{parsed['error_desc']}`", inline=True)
                        normal_embed.add_field(name="AMS Ver", value=f"`{parsed['ams_version']}`", inline=True)
                        normal_embed.add_field(name="HOS Ver", value=f"`{parsed['hos_version']}`", inline=True)
                        normal_embed.add_field(name="FAR", value=f"`{parsed['far']}`", inline=True)
                        normal_embed.add_field(name="ESR/PSTATE", value=f"`{parsed['esr']}` / `{parsed['pstate']}`", inline=True)
                        normal_embed.add_field(name="Module Base", value=f"`{parsed['module_base']}`", inline=True)

                        # Embed pointers
                        pointers = (
                            f"**PC:** `{parsed['pc']}`\n"
                            f"**LR:** `{parsed['lr']}`\n"
                            # f"**FP:** `{parsed['fp']}` | **SP:** `{parsed['sp']}`" # Too much verbosity
                        )
                        normal_embed.add_field(name="Registers", value=pointers, inline=False)

                        # Embed trace
                        trace_text = parsed["stack_trace"]
                        if len(trace_text) > 1000:
                            trace_text = trace_text[:990] + "\n..."
                        normal_embed.add_field(name="Stack Trace", value=f"```\n{trace_text}\n```", inline=False)

                        # x28 register must be good!
                        if not parsed["is_x28_good"]:
                            normal_embed.add_field(name="x28", value=f"Expected: `0x{EXPECTED_X28_CANARY:016X}`, got: `{parsed['x28']}` (Shouldn't happen).", inline=True)

                        # Finally, we give the embed
                        await message.reply(embed=normal_embed)


async def setup(bot):
    await bot.add_cog(AmsFatalParser(bot))
