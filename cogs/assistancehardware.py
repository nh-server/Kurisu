from __future__ import annotations

import logging
from os.path import dirname, join
from typing import TYPE_CHECKING

import discord
from discord.ext import commands

from utils.mdcmd import add_md_files_as_commands
from utils.utils import KurisuCooldown, simple_embed

if TYPE_CHECKING:
    from kurisu import Kurisu
    from utils.context import KurisuContext

logger = logging.getLogger(__name__)

# Key must be lower case
consoles = {
    # Microsoft
    'xbox': 'https://www.ifixit.com/Device/Xbox',
    'xbox360': 'https://www.ifixit.com/Device/Xbox_360',
    'xbox360s': 'https://www.ifixit.com/Device/Xbox_360_S',
    'xbox360e': 'https://www.ifixit.com/Device/Xbox_360_E',
    'xbox1': 'https://www.ifixit.com/Device/Xbox_One',
    'xbox1s': 'https://www.ifixit.com/Device/Xbox_One_S',
    'xbox1sdigital': 'https://www.ifixit.com/Device/Xbox_One_S_All_Digital_Edition',
    'xbox1x': 'https://www.ifixit.com/Device/Xbox_One_X',
    'xboxseriess': 'https://www.ifixit.com/Device/Xbox_Series_S',
    'xboxseriesx': 'https://www.ifixit.com/Device/Xbox_Series_X',

    # Nintendo
    'nes': 'https://www.ifixit.com/Device/Nintendo_Entertainment_System',
    'snes': 'https://www.ifixit.com/Device/Super_Nintendo',
    'n64': 'https://www.ifixit.com/Device/Nintendo_64',
    'gamecube': 'https://www.ifixit.com/Device/Nintendo_GameCube',
    'famicondisk': 'https://www.ifixit.com/Device/Nintendo_Famicom_Disk_System',
    'famicon': 'https://www.ifixit.com/Device/Nintendo_Family_Computer_%28Famicom%29',
    'wii': 'https://www.ifixit.com/Device/Nintendo_Wii',
    'wiifamily': 'https://www.ifixit.com/Device/Nintendo_Wii_2011',
    'wiimini': 'https://www.ifixit.com/Device/Nintendo_Wii_mini',
    'wiiu': 'https://www.ifixit.com/Device/Nintendo_Wii_U',
    'gameboy': 'https://www.ifixit.com/Device/Game_Boy',
    'gameboyadvance': 'https://www.ifixit.com/Device/Game_Boy_Advance',
    'gameboyadvancesp': 'https://www.ifixit.com/Device/Nintendo_Game_Boy_Advance_SP',
    'gameboycolor': 'https://www.ifixit.com/Device/Game_Boy_Color',
    'gameboymicro': 'https://www.ifixit.com/Device/Game_Boy_Micro',
    'gameboypocket': 'https://www.ifixit.com/Device/Game_Boy_Pocket',
    'ds': 'https://www.ifixit.com/Device/Nintendo_DS',
    'dslite': 'https://www.ifixit.com/Device/Nintendo_DS_Lite',
    'dsi': 'https://www.ifixit.com/Device/Nintendo_DSi',
    'dsixl': 'https://www.ifixit.com/Device/Nintendo_DSi_XL',
    '2ds': 'https://www.ifixit.com/Device/Nintendo_2DS',
    '3ds': 'https://www.ifixit.com/Device/Nintendo_3DS',
    '3dsxl': 'https://www.ifixit.com/Device/Nintendo_3DS_XL',
    'new3ds': 'https://www.ifixit.com/Device/Nintendo_3DS_2015',
    'new3dsxl': 'https://www.ifixit.com/Device/Nintendo_3DS_XL_2015',
    'new2dsxl': 'https://www.ifixit.com/Device/New_Nintendo_2DS_XL',
    'switch': 'https://www.ifixit.com/Device/Nintendo_Switch',
    'switcholed': 'https://www.ifixit.com/Device/Nintendo_Switch_OLED_Model',
    'switchlite': 'https://www.ifixit.com/Device/Nintendo_Switch_Lite',
    'joycon': 'https://www.ifixit.com/Device/Joy-Con',
    'procontroller': 'https://www.ifixit.com/Device/Switch_Pro_Controller',
    'gamewatch': 'https://www.ifixit.com/Device/Game_Watch_Nintendo',
    'gameboylight': 'https://www.ifixit.com/Device/Game_Boy_Light',
    "joycon2": "https://www.ifixit.com/Device/Nintendo_Switch_2_Joy-Con",
    "switch2": "https://www.ifixit.com/Device/Nintendo_Switch_2",

    # Sega
    'segacd': 'https://www.ifixit.com/Device/Sega_CD',
    'dreamcast': 'https://www.ifixit.com/Device/Sega_Dreamcast',
    'gamegear': 'https://www.ifixit.com/Device/Sega_Game_Gear',
    'genesis': 'https://www.ifixit.com/Device/Sega_Genesis',
    'genesis2': 'https://www.ifixit.com/Device/Sega_Genesis_II',
    'saturn': 'https://www.ifixit.com/Device/Sega_Saturn',
    'genesis3': 'https://www.ifixit.com/Device/Sega_genesis_3',
    'mastersystem': 'https://www.ifixit.com/Device/Sega_Master_System',
    'mastersystem2': 'https://www.ifixit.com/Device/Sega_Master_System_II',
    'nomad': 'https://www.ifixit.com/Device/Sega_Nomad',

    # Sony
    'playstation': 'https://www.ifixit.com/Device/PlayStation',
    'playstation2': 'https://www.ifixit.com/Device/PlayStation_2',
    'playstation2slim': 'https://www.ifixit.com/Device/PlayStation_2_Slimline',
    'playstation2slim75x': 'https://www.ifixit.com/Device/PlayStation_2_Slimline_SCPH-7500x',
    'playstation2slime9x': 'https://www.ifixit.com/Device/PlayStation_2_Slimline_SCPH-9000X',
    'playstation3': 'https://www.ifixit.com/Device/PlayStation_3',
    'playstation3slim': 'https://www.ifixit.com/Device/PlayStation_3_Slim',
    'playstation3superslim': 'https://www.ifixit.com/Device/PlayStation_3_Super_Slim',
    'playstation4': 'https://www.ifixit.com/Device/PlayStation_4',
    'playstation4slim': 'https://www.ifixit.com/Device/PlayStation_4_Slim',
    'playstation4pro': 'https://www.ifixit.com/Device/PlayStation_4_Pro',
    'playstation5': 'https://www.ifixit.com/Device/PlayStation_5',
    'playstation5slim': 'https://www.ifixit.com/Device/PlayStation_5_Slim',
    'playstationslim': 'https://www.ifixit.com/Device/PlayStation_One',
    'pspe': 'https://www.ifixit.com/Device/PSP_E1000',
    'vita': 'https://www.ifixit.com/Device/PlayStation_Vita',
    'psportal': 'https://www.ifixit.com/Device/PlayStation_Portal',
    'vitaslim': 'https://www.ifixit.com/Device/PS_Vita_Slim',
    'psp1000': 'https://www.ifixit.com/Device/PSP_1000',
    'psp2000': 'https://www.ifixit.com/Device/PSP_2000',
    'psp3000': 'https://www.ifixit.com/Device/PSP_3000',
    'pspgo': 'https://www.ifixit.com/Device/PSP_Go',

    # Steam
    'steamdeck': 'https://www.ifixit.com/Device/Steam_Deck',
    'steamdeckoled': 'https://www.ifixit.com/Device/Steam_Deck_OLED',

    # Misc
    'wonderswan': 'https://www.ifixit.com/Device/Bandai_WonderSwan',
    'rog-ally': 'https://www.ifixit.com/Device/Asus_ROG_Ally',
}

# Key must be lower case
alias = {
    # Microsoft
    "xboxone": "xbox1",
    "xbox1sd": "xbox1sdigital",

    # Nintendo (Home)
    "cube": "gamecube",
    "rvl": "wii",
    "wiifam": "wiifamily",
    "mini": "wiimini",
    "cafe": "wiiu",
    "wup": "wiiu",

    # Nintendo (GB* / Watch)
    "watch": "gamewatch",
    "gb": "gameboy",
    "dmg": "gameboy",
    "gba": "gameboyadvance",
    "agb": "gameboyadvance",
    "gbsp": "gameboyadvancesp",
    "sp": "gameboyadvancesp",
    "ags": "gameboyadvancesp",
    "gbc": "gameboycolor",
    "color": "gameboycolor",
    "cgb": "gameboycolor",
    "light": "gameboypocketlight",
    "mgb": "gameboypocket",
    "pocket": "gameboypocket",
    "gbm": "gameboymicro",
    "micro": "gameboymicro",
    "oxy": "gameboymicro",

    # Nintendo (*DS*)
    "ntr": "ds",
    "dsl": "dslite",
    "usg": "dslite",
    "twl": "dsi",
    "utl": "dsixl",
    "o2ds": "2ds",
    "ftr": "2ds",
    "o3ds": "3ds",
    "ctr": "3ds",
    "o3dsxl": "3dsxl",
    "spr": "3dsxl",
    "n3ds": "new3ds",
    "ktr": "new3ds",
    "n3dsxl": "new3dsxl",
    "red": "new3dsxl",
    "n2dsxl": "new2dsxl",
    "jan": "new2dsxl",

    # Nintendo (Switch*)
    "nx": "switch",
    "ns": "switch",
    "hac": "switch",
    "lite": "switchlite",
    "hdh": "switchlite",
    "switcho": "switcholed",
    "oled": "switcholed",
    "heg": "switcholed",
    "procon": "procontroller",
    "joycons": "joycon",
    "bee": "switch2",
    "osm": "switch2",
    "s2": "switch2",
    "joycons2": "joycon2",

    # Sega
    "gg": "gamegear",
    "ms": "mastersystem",

    # Sony
    "ps1": "playstation",
    "ps1slim": "playstationslim",
    "ps2": "playstation2",
    "ps2slim": "playstation2slim",
    "ps3": "playstation3",
    "ps3slim": "playstation3slim",
    "ps4": "playstation4",
    "ps4slim": "playstation4slim",
    "ps5": "playstation5",
    "ps5slim": "playstation5slim",

    # Misc
    "swan": "wonderswan",
    "ally": "rog-ally",
    "turbo": "turboexpress",
}

boards = {
    "dslite": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-dsl.png",
    "dsixl": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-dsixl.png",
    "3ds": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-o3ds.jpg",
    "3dsxl": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-o3dsxl.png",
    "2ds": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-o2ds.png",
    "new3ds": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-n3ds.png",
    "new3dsxl": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-n3dsxl.png",
    "new2dsxl": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-n2dsxl.png",
    "ds": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-ntr-compressed.png",
    "dsi": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-dsi-compressed.png",
    "switch": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/Board-switch-compressed.png",
    "switcholed": "https://hacksguidewiki.sfo3.digitaloceanspaces.com/hardwarewiki/OLED_board_diagram_compressed.png"
}

# Used for board command title
title = {
    "dslite": "DS Lite",
    "dsixl": "DSI XL",
    "3ds": "3DS (2011)",
    "3dsxl": "3DS XL (2011)",
    "2ds": "2DS",
    "new3ds": "\"New\" 3DS (2015)",
    "new3dsxl": "\"New\" 3DS XL (2015)",
    "new2dsxl": "\"New\" 2DS XL",
    "ds": "DS (Fat/NTR)",
    "dsi": "DSI (TWL)",
    "switch": "Switch (v1/v2)",
    "switcholed": "Switch OLED"
}

bits = {
    "gameboy": "JIS 1 or PH 1, most the time Y1",
    "gameboypocket": "JIS 1, Y1",
    "gameboycolor": "JIS 1, Y1",
    "gameboyadvance": "Y0, JIS 0",
    "gameboyadvancesp": "Y0, JIS 0",
    "gameboymicro": "Y00, JIS 00",
    "ds": "Y0, JIS 0",
    "dslite": "Y0, JIS 0",
    "dsi": "JIS 00",
    "dsixl": "JIS 00",
    "wiiu": "Y0, PH0, PH00",
    "3ds": "JIS 00",
    "3dsxl": "JIS 00",
    "2ds": "JIS 00",
    "new3ds": "PH 00, Sometimes Y00",
    "new3dsxl": "PH 1, PH 0",
    "new2dsxl": "PH 00, Y00",
    "switch": "PH 00, Y00",
    "switchlite": "PH 00, Y00",
    "switcholed": "PH 00, Y00",
    "joycon": "PH 00, Y00",
    "procontroller": "PH 00, Y00",
    "joycon2": "PH 0, PH00, Y00",
    "palmtx": "T6",
    "vita2000": "PH 0",
    "psp": "PH 00, PH000",
    "pspgo": "JIS 000",
    "turboexpress": "JIS 0, JIS 1",
    "gamegear": "PH 1, GB 4.5",
    "lynxII": "PH 1",
}


valid_ds = {'3ds', '3dsxl', 'new3ds', 'new3dsxl', '2ds', 'new2dsxl'}

IFIXIT_PH_WARNING = "\n[Avoid using IFixit PH Bits](https://hardware.hacks.guide/wiki/Ifixit_Situation)"

DEFAULT_POP = (
    "1. Inspect the motherboard visually for anything weird like crooked ribbons/broken connectors, corrosion, etc.\n"
    "2. Unplug the camera and attempt boot.\n"
    "3. Unplug the top lcd ribbon nd attempt boot.\n"
    "4. Unplug the bottom lcd ribbon and attempt boot.\n"
    "5. Unplug everything but required and attempt boot.\n"
    "6. Reseat every required ribbon and attempt boot.\n"
    "7. Likely misc ribbon or something else very bad. Ask in #hardware (With Pics)"
)

alt_pop = {
    "2ds": (
        "1. Inspect the motherboard visually for anything weird like crooked ribbons/broken connectors, corrosion, etc.\n"
        "2. Unplug outer camera and attempt boot, and attempt boot.\n"
        "3. Unplug both lcd data ribbons `(Both are required for the lcd to function)`, and attempt boot.\n"
        "4. Unplug everything but required, and attempt boot.\n"
        "5. Reseat everything left, including WIFI Module (if exists), and attempt boot.\n"
        "6. Likely something else very bad. Ask in #hardware (With Pics)."
    ),
    "new2dsxl": (
        "1. Inspect the motherboard visually for anything weird like crooked ribbons/broken connectors, corrosion, etc.\n"
        "2. Unplug outer camera and attempt boot, and attempt boot.\n"
        "3. Unplug inner camera and attempt boot, and attempt boot.\n"
        "2. Inspect Friction connectors for damage, bent up, and attempt boot. `.hw friction` for more info on the connectors.\n"
        "4. Unplug everything but required, and attempt boot.\n"
        "5. Reseat everything left if it still pops:\n"
        "6. Likely something else very bad. Ask in #hardware (With Pics).\n"
        "7. Pray"
    ),
}


def resolve_console(name: str) -> str:
    """Normalize console name and resolve to alias if applicable."""
    normalized = name.strip().lower()
    return alias.get(normalized, normalized)


def bit_warning(phrase: str) -> str:
    """Returns IFixit PH Bit warning inline"""
    return IFIXIT_PH_WARNING if "PH" in bits.get(phrase, "") else ""


class AssistanceHardware(commands.Cog):
    """
    General hardware commands that will mostly be used in the hardware but also other help channels.
    """

    data_dir = join(dirname(__file__), 'assistance-cmds')

    def __init__(self, bot: Kurisu):
        self.bot: Kurisu = bot

    @commands.group(cooldown=None, invoke_without_command=True, case_insensitive=True, aliases=['hw'])
    async def hardware(self, ctx: KurisuContext):
        """Links to one of multiple guides"""
        if isinstance(ctx.channel, discord.DMChannel) or ctx.channel == self.bot.channels['bot-cmds']:
            await ctx.send_help(ctx.command)
        else:
            await ctx.send(f'{ctx.author.mention}, if you wish to view the '
                           f'complete list of tutorials, send `.help hardware` to me in a {self.bot.channels["bot-cmds"]}.',
                           delete_after=10)

    @commands.dynamic_cooldown(KurisuCooldown(1, 5), commands.BucketType.channel)
    @commands.command()
    async def board(self, ctx: KurisuContext, console: str = ""):
        """Board diagram for the given console."""
        device = resolve_console(console)
        if device not in boards:
            embed = discord.Embed(
                description=f"{ctx.author.mention}, Board options are `{', '.join(boards)}",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=10)
            return

        embed = discord.Embed(title=f"System: {title[device]}", color=discord.Color.blue())
        embed.set_image(url=boards[device])
        await ctx.send(embed=embed)

    @commands.dynamic_cooldown(KurisuCooldown(1, 5), commands.BucketType.channel)
    @commands.command()
    async def bit(self, ctx: KurisuContext, console: str = ""):
        """Bit for the given console."""
        device = resolve_console(console)
        if device not in bits:
            await simple_embed(
                ctx,
                f"Invalid console, Options are `{', '.join(bits)}`",
                color=discord.Color.red()
            )
            return

        embed = discord.Embed(
            title=f"System: {title[device]}",
            color=discord.Color.gold(),
            description=(
                f"The screwdriver bits you need are `{bits[device]}`{bit_warning(device)}"
            )
        )
        await ctx.reply(embed=embed)

    @commands.dynamic_cooldown(KurisuCooldown(1, 5), commands.BucketType.channel)
    @commands.command()
    async def fix(self, ctx: KurisuContext, console: str = ""):
        """Board + Bits for the given console."""
        device = resolve_console(console)
        if device not in bits:
            await simple_embed(
                ctx,
                f"Invalid console, Options are `{', '.join(bits)}`",
                color=discord.Color.red()
            )
            return

        embed = discord.Embed(
            title=f"System: {title[device]}",
            color=discord.Color.gold(),
            description=(
                f"The screwdriver bits you need are `{bits[device]}`{bit_warning(device)}\n\n"
                f"If you need a guide, use this as *reference*, the screwdriver they tell you to use are wrong and the steps are questionable at best:\n{consoles[device]}"
            )
        )
        embed.set_image(url=boards[device])
        await ctx.reply(embed=embed)

    @commands.dynamic_cooldown(KurisuCooldown(1, 5), commands.BucketType.channel)
    @commands.command()
    async def pop(self, ctx: KurisuContext, console: str = ""):
        """Fix popping issue for the given console."""
        device = resolve_console(console)

        if device not in valid_ds:
            embed = discord.Embed(
                description=f"{ctx.author.mention}, Valid options are `{', '.join(valid_ds)}",
                color=discord.Color.red(),
            )
            await ctx.reply(embed=embed, delete_after=10)
            return

        steps = alt_pop.get(device, DEFAULT_POP)
        embed = discord.Embed(
            title=f"System: {title[device]}",
            color=discord.Color.blue(),
            description=(
                f"To open the console you need: {bits[device]}{bit_warning(device)}\n"
                f"{steps}\n\n"
                f"If you need a guide, use this as *reference*, the screwdriver they tell you to use are wrong and the steps are questionable at best:\n{consoles[device]}"
            )
        )
        embed.set_image(url=boards[device])
        await ctx.reply(embed=embed)


add_md_files_as_commands(AssistanceHardware, join(AssistanceHardware.data_dir, 'hardware'),
                         namespace=AssistanceHardware.hardware)  # type: ignore


async def setup(bot):
    await bot.add_cog(AssistanceHardware(bot))
