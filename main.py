from flask import Flask, request, jsonify, Response
import requests
import xml.sax.saxutils as saxutils
import json
import math
import base64
import zlib
import struct
import re
app = Flask(__name__)

SERVICOS_MESTRES = {
    "workspace": "Workspace",
    "lighting": "Lighting",
    "materialservice": "MaterialService",
    "replicatedfirst": "ReplicatedFirst",
    "replicatedstorage": "ReplicatedStorage",
    "serverscriptservice": "ServerScriptService",
    "serverstorage": "ServerStorage",
    "startergui": "StarterGui",
    "starterplayer": "StarterPlayer",
    "starterpack": "StarterPack",
    "teams": "Teams",
    "soundservice": "SoundService",
    "textchatservice": "TextChatService",
}

# Lista de propriedades que o Roblox exige estritamente como <bool>
PROPRIEDADES_BOOLEANAS = {
"Active", "AllowExternalCollisionCheck", "AllowInsertFreeModels", "AllowThirdPartySales", "AlternativeOnTop",
"AlwaysOnTop", "Anchored", "Animated", "Archivable", "AreNavMeshAnchorsRendered", "AutoAssign",
"AutoButtonColor", "AutoLocalize", "AutoRotate", "AutocompleteEnabled", "BackgroundTransparent", "Bright", "Broken",
"CanBeDropped", "CanCollide", "CanQuery", "CanTouch", "CanLoadCharacterApperance", "CartographicMode", "CastShadow", "Checkpoints",
"ClassicChatEnabled", "ClipsDescendants", "Collidable", "ConstantBlur", "Continuous", "CoreGuiNavigationEnabled",
"Defends", "DevEnableMouseLock", "Disabled", "DoubleSided", "Draggable", "Editable", "EditorEnabled", "Enabled",
"EnforceInboundOrdering", "Expandable", "Extended", "External", "FilteringEnabled", "FluidInfluenced",
"ForceDraftDynamicSoundResolution", "FramerateManager", "FreeCamera", "GamePassMatchesRequired", "GlobalShadows",
"GridRotate", "GridScale", "GridSnap", "GuestHasPermissions", "GuiNavigationEnabled", "HardwareMouse",
"HasAttributes", "HasJoints", "HasScript", "HasVerifiedBadge", "HeadLocked", "HeadsUpDisplay", "HidesWithWorkspace",
"HtmlFormat", "Hybrid", "IgnoreGuiInset", "IgnoreRaycast", "IgnoreWater", "IncludeInBoundaries",
"Interactable", "Internal", "InverseKinematics", "IsActivated", "IsAncestryLocked", "IsAvatarAnimationFrame",
"IsClient", "IsClosed", "IsDynamic", "IsFinished", "IsGrounded", "IsLoaded", "IsPlaying",
"IsReady", "IsRunMode", "IsScriptable", "IsServer", "IsSmooth", "IsSpaceEmpty", "IsStudio",
"IsVerified", "Jump", "JumpPowerEnabled", "KeepCharacterAppearance", "Killed", "Legacy", "LineDrawing",
"Linked", "LoadCharacter", "LoadCharacterAppearance", "LocalPlayerInternal", "Locked", "Loop",
"Looped", "Looping", "LowQuality", "ManualActivationOnly", "MapInboundToOutbound", "Massless",
"Match", "MatchCase", "MaximizeButton", "MenuVisible", "MeshCache", "MicroprofilerStarted",
"Modal", "Muted", "Native", "NavigationActive", "NavMeshRendered", "NeedsPadding", "Neutral",
"NoAtmosphere", "Nonstrict", "NoSelection", "OccludesLeftEye", "OccludesRightEye", "OnAxis",
"OnCeiling", "OnGround", "OnWall", "Open", "Overlay", "Override", "OverrideMouseIconBehavior",
"Padding", "PanEnabled", "PhysicsAnalyzer", "PinchEnabled", "PlayOnRemove", "Playing",
"ProcessReceived", "ProximityPromptDisplay", "PublishDisabled", "Quadratic", "Quitting", "Randomize",
"ReadOnly", "ReceivedNetworkUpdate", "Rendered", "RequiresLineOfSight", "RequiresNeck", "ResetOnSpawn",
"Resizable", "ResponseCheck", "RichText", "Rigid", "RobloxLocked", "RotateEnabled", "Running",
"SafeMode", "ScaleAndOffset", "ScaleWithInterface", "ScrollbarVisible", "ScrollingEnabled", "Secure",
"Selectable", "Selected", "Shadows", "Shareable", "ShowDevelopmentGui", "ShowInGui", "ShowNativeInput",
"Sit", "SmoothLayout", "SnapToGrid", "SoundEnabled", "Spatial", "StreamingEnabled", "Strict",
"StudioInterface", "Synchronized", "Temporary", "TextEditable", "TextScaled", "TextWrapped",
"TextureLocked", "ThirdPartySales", "Tile", "Toggled", "TouchEnabled", "Tracking", "Transforms",
"Transparent", "Unanchored", "Unique", "Unit", "UpdateData", "Use2022Materials", "UsePartColor",
"UserHeadLocked", "ValidateToggle", "Value", "VideoSupported", "VignetteEnabled", "VirtualClose",
"Visible", "VisibleConstraint", "VoiceChatEnabled", "Warped", "WheelForward", "WiresVisible",
"WriteAccess", "XAxisEnabled", "YAxisEnabled", "ZAxisEnabled", "GameplayPaused", "HasVerifiedBadges", 
"BubbleChat", "AutoCharacterLoads", "ClassicChat", "ChatTranslationEnabled", "CreateDefaultCommands",
"CreateDefaultTextChannels", "AutocompleteVisible", "AutoAssignable", "AutoColorCharacters", "Outlines",
"CharacterAutoLoads", "AutoJumpEnabled", "CharacterUseJumpPower", "EnableMouseLockOption", "UserEmotesEnabled",
"ClickablePrompt", "VRTiltAndRollEnabled", "AllowTeamChangeOnTouch", "ResetPlayerGuiOnSpawn", "SelectionGroup",
"ClipToDeviceSafeArea", "ClearTextOnFocus", "MultiLine", "TailVisible", "AcousticSimulationEnabled",
"DiffractionEnabled", "OcclusionEnabled", "RespectFilteringEnabled", "ReverbEnabled", "AudioCanCollide",
"Decoration"
}

PROPERTIES_CONTENT = {
"Texture", "Image", "TextureId", "ImageId", "MeshId", "SoundId", "ColorMap", "NormalMap", "MetalnessMap", "RoughnessMap"
}

# Tabela expandida de Tokens Enum oficiais do Roblox
MAPA_ENUM_NUMERICO = {
    # ScreenOrientation (StarterGui / ScreenGui)
    "LandscapeLeft": 0, "LandscapeRight": 1, "LandscapeSensor": 2, "Portrait": 3, "Sensor": 4,

    # ScreenInsets
    "None": 0, "DeviceSafeInsets": 1, "CoreUISafeInsets": 2, "TopbarSafeInsets": 3,
    
    # SafeAreaCompatibility
    "None": 0, "FullscreenExtension": 1,
    
    # Face / NormalId (Decal, Texture, SurfaceGui)
    "Right": 0, "Top": 1, "Back": 2, "Left": 3, "Bottom": 4, "Front": 5,

    # Fonts
    "Legacy": 0, "Arial": 1, "ArialBold": 2, "SourceSans": 3, "SourceSansBold": 4,
    "SourceSansItalic": 5, "SourceSansLight": 6, "SourceSansSemibold": 7,
    "Bodoni": 8, "Garamond": 9, "Courier": 10, "Animate": 11, "Gotham": 12,
    "GothamSemibold": 13, "GothamBold": 14, "GothamBlack": 15, "FredokaOne": 16,
    "Arcade": 17, "FiraMono": 18, "Roboto": 19, "RobotoCondensed": 20, "RobotoMono": 21,

    # ScaleType / SizeConstraint / AutomaticSize / SortOrder
    "Stretch": 0, "Tile": 1, "Slice": 2, "Fit": 3, "Crop": 4,
    "RelativeXY": 0, "RelativeXX": 1, "RelativeYY": 2, "None": 0,
    "X": 1, "Y": 2, "XY": 3,
    "LayoutOrder": 0, "Name": 1,

    # Material
    "Plastic": 256, "SmoothPlastic": 272, "Neon": 288, "Wood": 512,
    "WoodPlanks": 528, "Marble": 784, "Basalt": 788, "Slate": 800,
    "CrackedLava": 804, "Concrete": 816, "Granite": 832, "Brick": 848,
    "Pebble": 864, "Cobblestone": 880, "Rock": 896, "Sand": 1280,
    "Fabric": 1296, "Ice": 1536, "Glass": 1568, "ForceField": 1584,
    "Foil": 1792, "Metal": 1056, "DiamondPlate": 1072, "CorrodedMetal": 1088,

    # Technology / Lighting
    "Compatibility": 0, "Voxel": 1, "ShadowMap": 2, "Future": 3,

    # SurfaceType / FormFactor / PartType
    "Smooth": 0, "Glue": 1, "Weld": 2, "Studs": 3, "Inlet": 4, "Universal": 5, "Hinge": 6, "Motor": 7,
    "Ball": 0, "Block": 1, "Cylinder": 2, "Wedge": 3, "CornerWedge": 4,

    # ZIndexBehavior
    "Global": 0,
    "Sibling": 1
}

def RefToRbx(valor):
    if valor is None:
        return "RBX0"
    numeros = re.findall(r"\d+", str(valor))
    if not numeros:
        return "RBX0"
    return f"RBX{int(numeros[0])+1}"
    
def converter_cor(valor):
    r, g, b = 0.0, 0.0, 0.0
    if isinstance(valor, dict):
        r = float(valor.get("R", valor.get("r", 0.0)))
        g = float(valor.get("G", valor.get("g", 0.0)))
        b = float(valor.get("B", valor.get("b", 0.0)))
    elif isinstance(valor, (list, tuple)) and len(valor) >= 3:
        r, g, b = float(valor[0]), float(valor[1]), float(valor[2])

    rf = r / 255.0 if r > 1.0 else r
    gf = g / 255.0 if g > 1.0 else g
    bf = b / 255.0 if b > 1.0 else b

    return rf, gf, bf

def tratar_propriedade_individual(nome_prop, valor, force=None):
    if valor is None or nome_prop in ["ClassName", "Name", "Parent", "FormFactor"]:
        return ""
    
    # 0. FORÇA O TIPO - SEM TRAVAR NO "Value"
    if force:
        if force == "string":
            return f'<string name="{nome_prop}">{saxutils.escape(str(valor))}</string>'
        if force == "double":
            return f'<double name="{nome_prop}">{float(valor)}</double>'
        if force == "int":
            return f'<int name="{nome_prop}">{int(valor)}</int>'
        if force == "bool":
            val_bool_str = "true" if str(valor).lower() in ["true", "1", "yes"] or valor is True else "false"
            return f'<bool name="{nome_prop}">{val_bool_str}</bool>'
        if force == "Ref":
            if isinstance(valor, dict) and valor.get("ReferentID") is not None:
                return f'<ref name="{nome_prop}">RBX_{valor.get("ReferentID")}</ref>'
            return f'<ref name="{nome_prop}">null</ref>'
        if force == "Color3":
            if isinstance(valor, dict):
                rf, gf, bf = converter_cor(valor)
                return f'<Color3 name="{nome_prop}"><R>{rf}</R><G>{gf}</G><B>{bf}</B></Color3>'
            return f'<Color3 name="{nome_prop}"><R>1</R><G>1</G><B>1</B></Color3>'
        if force == "Vector3":
            if isinstance(valor, dict) and "X" in valor:
                return f'<Vector3 name="{nome_prop}"><X>{float(valor["X"])}</X><Y>{float(valor["Y"])}</Y><Z>{float(valor["Z"])}</Z></Vector3>'
            return f'<Vector3 name="{nome_prop}"><X>0</X><Y>0</Y><Z>0</Z></Vector3>'
        if force == "Vector2":
            if isinstance(valor, dict) and "X" in valor:
                return f'<Vector2 name="{nome_prop}"><X>{float(valor["X"])}</X><Y>{float(valor["Y"])}</Y></Vector2>'
        if force == "Vector2int16":
            if isinstance(valor, dict) and "X" in valor:
                return f'<Vector2int16 name="{nome_prop}"><X>{int(valor["X"])}</X><Y>{int(valor["Y"])}</Y></Vector2int16>'
        if force == "Vector3int16":
            if isinstance(valor, dict) and "X" in valor:
                return f'<Vector3int16 name="{nome_prop}"><X>{int(valor["X"])}</X><Y>{int(valor["Y"])}</Y><Z>{int(valor["Z"])}</Z></Vector3int16>'
        if force == "CFrame":
            if isinstance(valor, list) and len(valor) in [12, 16]:
                return f'<CoordinateFrame name="{nome_prop}"><X>{valor[0]}</X><Y>{valor[1]}</Y><Z>{valor[2]}</Z><R00>{valor[3]}</R00><R01>{valor[4]}</R01><R02>{valor[5]}</R02><R10>{valor[6]}</R10><R11>{valor[7]}</R11><R12>{valor[8]}</R12><R20>{valor[9]}</R20><R21>{valor[10]}</R21><R22>{valor[11]}</R22></CoordinateFrame>'
        if force == "BrickColor":
            return f'<BrickColor name="{nome_prop}">{int(valor) if isinstance(valor, int) else saxutils.escape(str(valor))}</BrickColor>'
        if force == "Ray":
            if isinstance(valor, dict) and "Origin" in valor and "Direction" in valor:
                o = valor["Origin"]
                d = valor["Direction"]
                return f'<Ray name="{nome_prop}"><Origin><X>{float(o["X"])}</X><Y>{float(o["Y"])}</Y><Z>{float(o["Z"])}</Z></Origin><Direction><X>{float(d["X"])}</X><Y>{float(d["Y"])}</Y><Z>{float(d["Z"])}</Z></Direction></Ray>'
            if isinstance(valor, list) and len(valor) == 6:
                return f'<Ray name="{nome_prop}"><Origin><X>{valor[0]}</X><Y>{valor[1]}</Y><Z>{valor[2]}</Z></Origin><Direction><X>{valor[3]}</X><Y>{valor[4]}</Y><Z>{valor[5]}</Z></Direction></Ray>'
            return f'<Ray name="{nome_prop}"><Origin><X>0</X><Y>0</Y><Z>0</Z></Origin><Direction><X>0</X><Y>0</Y><Z>0</Z></Direction></Ray>'
        if force == "UDim":
            if isinstance(valor, dict):
                s = float(valor.get("Scale", valor.get("scale", 0)))
                o = int(valor.get("Offset", valor.get("offset", 0)))
                return f'<UDim name="{nome_prop}"><S>{s}</S><O>{o}</O></UDim>'
        if force == "UDim2":
            if isinstance(valor, dict) and "X" in valor and "Y" in valor:
                xs = float(valor["X"].get("Scale", 0))
                xo = int(valor["X"].get("Offset", 0))
                ys = float(valor["Y"].get("Scale", 0))
                yo = int(valor["Y"].get("Offset", 0))
                return f'<UDim2 name="{nome_prop}"><XS>{xs}</XS><XO>{xo}</XO><YS>{ys}</YS><YO>{yo}</YO></UDim2>'
                
    # 1. TRATAMENTO ESTRITO DE BOOLEANOS (IgnoreGuiInset, Enabled, etc)
    if isinstance(valor, bool) or nome_prop in PROPRIEDADES_BOOLEANAS:
        if isinstance(valor, str):
            val_bool_str = "true" if valor.lower() in ["true", "1", "yes"] else "false"
        else:
            val_bool_str = "true" if bool(valor) is True else "false"
        return f'<bool name="{nome_prop}">{val_bool_str}</bool>'

    # 2. STRINGS E ENUMS (ScreenOrientation, Face, Material, etc)
    if isinstance(valor, str):
        val_limpo = valor.strip()
        
        # Remove prefixo 'Enum.Grupo.Nome' se existir
        if "Enum." in val_limpo:
            val_limpo = val_limpo.split(".")[-1]

        # Mapeamento para token numérico
        if val_limpo in MAPA_ENUM_NUMERICO:
            token_val = MAPA_ENUM_NUMERICO[val_limpo]
            return f'<token name="{nome_prop}">{token_val}</token>'

        # Conteúdo de Asset/Textura
        if nome_prop in PROPERTIES_CONTENT or val_limpo.startswith("rbxassetid://"):
            return f'<Content name="{nome_prop}"><url>{saxutils.escape(val_limpo)}</url></Content>'

        # String padrão
        return f'<string name="{nome_prop}">{saxutils.escape(val_limpo)}</string>'

    # 3. DICIONÁRIOS / TABELAS (UDim, UDim2, Vector3, Color3, Enums em Tabela)
    if isinstance(valor, dict):
        if valor.get("Type") == "Font" and valor.get("Value") is not None:
            value_full = valor.get("Value")
            value_family = value_full["Family"]
            value_weight = value_full["Weight"]
            value_style = value_full["Style"].split(".")[-1]
            return f'<{nome_prop} name="{nome_prop}">\n<Family><url>{value_family}</url></Family>\n<Weight>{value_weight}</Weight>\n<Style>{value_style}</Style>\n<CachedFaceId>0</CachedFaceId>\n</{nome_prop}>'
    
        # Enum vindo em formato de tabela Luau {EnumType = ..., Name = "Sensor"}
        if valor.get("Type") == "Referent" and valor.get("ReferentID") is not None:
            instance_value = valor.get("ReferentID")
            return f'<ref name="{nome_prop}">RBX_{instance_value}</ref>'
            
        if valor.get("Type") == "Enum" and valor.get("ID") is not None:
            value_enum = valor.get("ID")
            return f'<token name="{nome_prop}">{value_enum}</token>'

        if "Name" in valor:
            nome_enum = str(valor["Name"]).strip()
            if nome_enum in MAPA_ENUM_NUMERICO:
                return f'<token name="{nome_prop}">{MAPA_ENUM_NUMERICO[nome_enum]}</token>'

        # UDim2
        if "X" in valor and "Y" in valor and isinstance(valor.get("X"), dict) and isinstance(valor.get("Y"), dict):
            xs = float(valor["X"].get("Scale", valor["X"].get("scale", 0)))
            xo = int(valor["X"].get("Offset", valor["X"].get("offset", 0)))
            ys = float(valor["Y"].get("Scale", valor["Y"].get("scale", 0)))
            yo = int(valor["Y"].get("Offset", valor["Y"].get("offset", 0)))
            return f'<UDim2 name="{nome_prop}"><XS>{xs}</XS><XO>{xo}</XO><YS>{ys}</YS><YO>{yo}</YO></UDim2>'

        # UDim (Simples)
        if ("Scale" in valor or "scale" in valor) and ("Offset" in valor or "offset" in valor) and "X" not in valor:
            s = float(valor.get("Scale", valor.get("scale", 0)))
            o = int(valor.get("Offset", valor.get("offset", 0)))
            return f'<UDim name="{nome_prop}"><S>{s}</S><O>{o}</O></UDim>'

        # Vector3
        if "X" in valor and "Y" in valor and "Z" in valor:
            return f'<Vector3 name="{nome_prop}"><X>{float(valor["X"])}</X><Y>{float(valor["Y"])}</Y><Z>{float(valor["Z"])}</Z></Vector3>'

        # Vector2
        if "X" in valor and "Y" in valor and "Z" not in valor:
            return f'<Vector2 name="{nome_prop}"><X>{float(valor["X"])}</X><Y>{float(valor["Y"])}</Y></Vector2>'

        # Color3
        if ("R" in valor or "r" in valor) and ("G" in valor or "g" in valor) and ("B" in valor or "b" in valor):
            rf, gf, bf = converter_cor(valor)
            return f'<Color3 name="{nome_prop}"><R>{rf}</R><G>{gf}</G><B>{bf}</B></Color3>'

    # 4. ARRAYS (CFrame)
    if isinstance(valor, list):
        if len(valor) in [12, 16]:
            return f'''<CoordinateFrame name="{nome_prop}">
                <X>{valor[0]}</X><Y>{valor[1]}</Y><Z>{valor[2]}</Z>
                <R00>{valor[3]}</R00><R01>{valor[4]}</R01><R02>{valor[5]}</R02>
                <R10>{valor[6]}</R10><R11>{valor[7]}</R11><R12>{valor[8]}</R12>
                <R20>{valor[9]}</R20><R21>{valor[10]}</R21><R22>{valor[11]}</R22>
            </CoordinateFrame>'''

    # 5. NÚMEROS / TOKENS
    if isinstance(valor, float):
        return f'<float name="{nome_prop}">{valor}</float>'

    if isinstance(valor, int):
        # Se for propriedade conhecida de Enum e vier como número direto, envia como token
        if nome_prop in ["ScreenOrientation", "Face", "Material", "Font", "ScaleType", "SortOrder"]:
            return f'<token name="{nome_prop}">{valor}</token>'
        return f'<int name="{nome_prop}">{valor}</int>'

    return ""

def processar_dicionario_propriedades(props_dict):
    xml_props = []
    classname = props_dict.get("ClassName", "Part")
    for k, v in props_dict.items():
        name = k
        value = v
        if name == "MaterialVariant":
            name = "MaterialVariantSerialized"

        no_xml = ""
        if nane == "Value":
            if classname == "StringValue":
                no_xml = tratar_propriedade_individual(name, value, "string")
            elif classname == "NumberValue":
                no_xml = tratar_propriedade_individual(name, value, "double")
            elif classname == "IntValue":
                no_xml = tratar_propriedade_individual(name, value, "int")
            elif classname == "BoolValue":
                no_xml = tratar_propriedade_individual(name, value, "bool")
            elif classname == "ObjectValue":
                no_xml = tratar_propriedade_individual(name, value, "Ref")
            elif classname == "Color3Value":
                no_xml = tratar_propriedade_individual(name, value, "Color3")
            elif classname == "Vector3Value":
                no_xml = tratar_propriedade_individual(name, value, "Vector3")
            elif classname == "CFrameValue":
                no_xml = tratar_propriedade_individual(name, value, "CFrame")
            elif classname == "BrickColorValue":
                no_xml = tratar_propriedade_individual(name, value, "BrickColor")
            elif classname == "RayValue":
                no_xml = tratar_propriedade_individual(name, value, "Ray")
            elif classname == "DoubleConstrainedValue":
                no_xml = tratar_propriedade_individual(name, value, "double")
            elif classname == "IntConstrainedValue":
                no_xml = tratar_propriedade_individual(name, value, "int")
            else:
                no_xml = tratar_propriedade_individual(name, value)
        else:
            no_xml = tratar_propriedade_individual(name, value)
        
        if no_xml:            
            xml_props.append(f"            {no_xml}")

    return "\n".join(xml_props)

def gerar_material_colors_customizado(cores_dict):
    ordem_materiais = [
        "WoodPlanks", "Basalt", "Slate", "CrackedLava", "Concrete", 
        "Limestone", "Pavement", "Brick", "Cobblestone", "Rock", 
        "Sandstone", "Grass", "LeafyGrass", "Sand", "Snow", 
        "Mud", "Ground", "Asphalt", "Salt", "Ice", "Glacier"
    ]
    
    hex_valores = []
    for material in ordem_materiais:
        rgb = cores_dict.get(material, {"r": 255, "g": 255, "b": 255})
        hex_str = f"{rgb['r']:02X}{rgb['g']:02X}{rgb['b']:02X}"
        hex_valores.append(hex_str)
        
    hex_completo = "".join(hex_valores)
    return f'{hex_completo}'

def processar_objetos_xml(TableData):
    xml_output = []
    if isinstance(TableData, list):
        for idx, a in enumerate(TableData):
            if isinstance(a, dict):
                props = a.get("Properties", {})
                children = a.get("Children", []) or a.get("Objects", [])
                script_code = a.get("Script") or (props.get("Source") if isinstance(props, dict) else None)
                ref = a.get("Referent")
                
                if not isinstance(props, dict):
                    props = {}

                class_name = props.get("ClassName", "Part")
                obj_name = props.get("Name", f"Object_{idx}")

                if ref:
                    ref_id = f"RBX_{ref}"
                else:
                    ref_id = f"RBX_OBJ_{idx}_{abs(hash(obj_name))}"
                if class_name == "Terrain":
                    material_colors_base64 = f'E0o~>XYV▯▯▯▯aIΟΛ§¬”lcdfέδελύ”¹_ypbKJJ,hCPTT††vΜί@ωσ' #gerar_material_colors_customizado(material_colors)

                    item_str = f'<Item class="{class_name}" referent="{ref_id}">\n  <Properties>\n    <string name="Name">{saxutils.escape(str(obj_name))}</string>\n    <BinaryString name="MaterialColors">{material_colors_base64}</BinaryString>'
                else:
                    item_str = f'<Item class="{class_name}" referent="{ref_id}">\n  <Properties>\n    <string name="Name">{saxutils.escape(str(obj_name))}</string>'
                
                props_xml = processar_dicionario_propriedades(props)
                if props_xml:
                    item_str += f"\n{props_xml}"

                if script_code or class_name in ["Script", "LocalScript", "ModuleScript"]:
                    codigo_str = str(script_code) if script_code is not None else ""
                    item_str += f'\n    <ProtectedString name="Source">{saxutils.escape(codigo_str)}</ProtectedString>'

                item_str += '\n  </Properties>'

                if children and isinstance(children, list):
                    item_str += processar_objetos_xml(children)

                item_str += '\n</Item>'
                xml_output.append(item_str)

    return "\n".join(xml_output)

def processar_terrain_xml(terrain_data, terrain_material_color):
    dados_json = json.dumps(terrain_data)
    material_colors_json = json.dumps(terrain_material_color)
    source_script = f"""
task.wait(1) -- Aguarda o Workspace e o Terrain carregarem completamente

local HttpService = game:GetService("HttpService")
local success, TerrainData = pcall(function()
    return HttpService:JSONDecode('{dados_json}')
end)
if not success or not TerrainData then
    warn("Erro ao decodificar JSON do TerrainData:", TerrainData)
    return
end
local success2, TerrainColor = pcall(function()
    return HttpService:JSONDecode('{material_colors_json}')
end)
if not success2 then
    warn("Erro ao decodificar JSON do TerrainColor:", TerrainColor)
    return
end
local Terrain = workspace:FindFirstChildOfClass("Terrain")
if not Terrain then
    warn("Terrain não encontrado no Workspace!")
    return
end
local function parseValor(val)
    if typeof(val) == "string" then
        local numeros = {{}}
        for num in val:gmatch("[-%d%.]+") do
            table.insert(numeros, tonumber(num))
        end
        if #numeros == 3 then
            return Vector3.new(numeros[1], numeros[2], numeros[3])
        elseif #numeros == 12 then
            return CFrame.new(unpack(numeros))
        elseif #numeros == 1 and val:match("^%d+$") then
            return tonumber(val)
        else
            local number = tonumber(val)
            if number then
                return number
            end
            local Material = tostring(val):split(".")
            if #Material >= 3 then
                return Enum.Material[Material[3]]
            end
            return val
        end
    elseif type(val) == "number" then
        return val
    end
    return val
end
for _, terraindata in pairs(TerrainData) do
    if not terraindata.a then continue end
    local a = terraindata.a
    local b = parseValor(terraindata.b)
    local c = parseValor(terraindata.c)
    local d = parseValor(terraindata.d)
    local e = parseValor(terraindata.e)
    if a == "Ball" then
        Terrain:FillBall(b, c, d, e)
    elseif a == "Cylinder" then
        Terrain:FillCylinder(b, c, d, e)
    elseif a == "Wedge" then
        Terrain:FillWedge(b, c, d, e)
    elseif a == "Block" then
        Terrain:FillBlock(b, c, d, e)
    end
end
for _, terraincolor in pairs(Enum.Material:GetEnumItems()) do
    local matName = tostring(terraincolor.Name)
    local rgb = TerrainColor[matName]
    if rgb then
        Terrain:SetMaterialColor(terraincolor, Color3.new(rgb.R, rgb.G, rgb.B))
    end
end
"""

    return f'''<Item class="Script" referent="RBX_TerrainLoader">
    <Properties>
        <string name="Name">TerrainLoader</string>
        <bool name="Enabled">true</bool>
        <ProtectedString name="Source">{source_script}</ProtectedString>
    </Properties>
</Item>'''

def construir_rbxlx_completo(part_data_dict, terrain_data_dict, terrain_material_color_dict):
    servicos_dados_finais = {
        s_nome: {"props": {}, "objects": [], "referent": ""}
        for s_nome in SERVICOS_MESTRES.values()
    }

    if isinstance(part_data_dict, dict):
        for chave_entrada, servico_dados in part_data_dict.items():
            chave_low = str(chave_entrada).strip().lower()
            servico_oficial = SERVICOS_MESTRES.get(chave_low)

            if not servico_oficial:
                continue

            objetos = []
            ref = ""
            propriedades_recebidas = {}

            if isinstance(servico_dados, dict):
                objetos = servico_dados.get("Objects", []) or servico_dados.get("Children", [])
                ref = servico_dados.get("Referent", "")
                if "Properties" in servico_dados and isinstance(servico_dados["Properties"], dict):
                    propriedades_recebidas = servico_dados["Properties"]
                else:
                    propriedades_recebidas = {k: v for k, v in servico_dados.items() if k not in ["Objects", "Children", "Referent"]}

            elif isinstance(servico_dados, list):
                objetos = servico_dados
                ref = ""

            servicos_dados_finais[servico_oficial]["props"].update(propriedades_recebidas)
            servicos_dados_finais[servico_oficial]["objects"] = objetos
            servicos_dados_finais[servico_oficial]["referent"] = ref

    elif isinstance(part_data_dict, list):
        servicos_dados_finais["Workspace"]["objects"] = part_data_dict

    outros_servicos_list = []
    for s_nome, dados in servicos_dados_finais.items():
        ref_id = dados.get("referent", "")
        if ref_id and ref_id != "":
            if str(ref_id).upper().startswith("RBX_"):
                ref_servico = str(ref_id).upper()
            else:
                ref_servico = f"RBX_{str(ref_id).upper()}"
        else:
            ref_servico = f"RBX_SERVICE_{s_nome.upper()}"

        props_xml = processar_dicionario_propriedades(dados["props"])
        objs_xml = processar_objetos_xml(dados["objects"])
        if s_nome == "ServerScriptService":
            objs_xml += processar_terrain_xml(terrain_data_dict, terrain_material_color_dict)

        extra_props = ""
        if s_nome == "Workspace":
            extra_props = '            <bool name="FilteringEnabled">true</bool>\n'

        outros_servicos_list.append(f'''
    <Item class="{s_nome}" referent="{ref_servico}">
        <Properties>
            <string name="Name">{s_nome}</string>
{extra_props}{props_xml}
        </Properties>
{objs_xml}
    </Item>''')

    outros_servicos_str = "".join(outros_servicos_list)
    rbxlx_str = f'''<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">
    <Meta name="ExplicitAutoJoints">true</Meta>
    <External>null</External>
    <External>nil</External>
    {outros_servicos_str}
</roblox>'''

    return rbxlx_str.encode('utf-8')

@app.route('/publicar', methods=['POST'])
def publicar():
    try:
        dados_json = request.json
        part_data = dados_json.get('PartData')
        terrain_data = dados_json.get('TerrainData')
        api_key = request.headers.get('x-api-key')
        universe_id = request.headers.get('universe-id')
        place_id = request.headers.get('place-id')
        terrain_material_color = dados_json.get('TerrainMaterialColor')
        if not api_key or not universe_id or not place_id:
            return jsonify({"erro": "Headers obrigatorios faltando."}), 400

        conteudo_rbxlx = construir_rbxlx_completo(part_data, terrain_data, terrain_material_color)
        url_roblox = f"https://apis.roblox.com/universes/v1/{universe_id}/places/{place_id}/versions?versionType=Published"
        headers_roblox = {
            "x-api-key": api_key,
            "Content-Type": "application/xml",
            "User-Agent": "RobloxOpenCloudClient/1.0"
        }

        resposta = requests.post(url_roblox, headers=headers_roblox, data=conteudo_rbxlx)

        return jsonify({
            "status": resposta.status_code,
            "resposta_roblox": resposta.text
        })

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/GetGames', methods=['GET'])
def GetGames():
    try:
        userId = request.args.get('userId') or request.args.get('id')
        if not userId:
            return jsonify({'erro': 'manda ?userId=123'}), 400

        headers = {'User-Agent': 'Mozilla/5.0'}

        r = requests.get(
            f'https://games.roblox.com/v2/users/{userId}/games',
            headers=headers
        ).json()

        jogos = []
        for jogo in r.get('data', []):
            root = jogo.get('rootPlace') or {}
            if not root.get('id'):
                continue

            jogos.append({
                'name': jogo.get('name'),
                'universeId': jogo.get('id'),
                'placeId': root.get('id')
            })

        return jsonify(jogos)
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

import os
import lz4.block

API_KEY = "xF7CU6YnsE6jGbrKmaxaPaoIlgkPLp5EUCmLrzV3Zxtc43P0ZXlKaGJHY2lPaUpTVXpJMU5pSXNJbXRwWkNJNkluTnBaeTB5TURJeExUQTNMVEV6VkRFNE9qVXhPalE1V2lJc0luUjVjQ0k2SWtwWFZDSjkuZXlKaGRXUWlPaUpTYjJKc2IzaEpiblJsY201aGJDSXNJbWx6Y3lJNklrTnNiM1ZrUVhWMGFHVnVkR2xqWVhScGIyNVRaWEoyYVdObElpd2lZbUZ6WlVGd2FVdGxlU0k2SW5oR04wTlZObGx1YzBVMmFrZGlja3R0WVhoaFVHRnZTV3huYTFCTWNEVkZWVU50VEhKNlZqTmFlSFJqTkROUU1DSXNJbTkzYm1WeVNXUWlPaUl5TURNMU5qVTROelUwSWl3aVpYaHdJam94TnpnNU16VTJNelkzTENKcFlYUWlPakUzT0Rrek5USTNOamNzSW01aVppSTZNVGM0T1RNMU1qYzJOMzAuUXVyaDllaXpRWDZ1M2tyTjBuVVlXSXdQQzd2M0FBZ2ZWYTFkNzQ5TmVlQUZqMGRIdHdEYkd1LTFicTcyT1A0WUQ0YXRIN2FzRm5UU04wY2wzeFlpZkVRV1VIN3ozVk92Q0RvSVR0TE9icVF4VV9tUEU1QmQ5NGtjMTNJbnJhLVJoNUVSMlREakhxam02RDhqekpsUDdMY2VVNnlNZ2pkSk1YaHI1ZVdjUWRIcTU5THpQNGdtTGduT0QwR25Scl9XUUhYODlCMmhHc2FNd19NQXhCQWdwOWtPcUZBTmg4azV6M0o0OExkTUlBRzNxNTZ2RmhKaVBIenhya285d180RVh0UEZIbTFOOFM3Sm9ybGQ5UGVLSkVJeXFSSzZFclcxck1yOG4tbVAtX293aUZGbmFoc3ItWmZLcm93MF95OVVlU1pDMG82ZHYzbUpzUkxpX0ZLUDJn"

def u8(b,p):
    if p+1 > len(b): raise ValueError("EOF")
    return b[p],p+1

def u32(b,p):
    if p+4 > len(b): raise ValueError("EOF")
    return struct.unpack_from("<I",b,p)[0],p+4

def f32(b,p):
    if p+4 > len(b): raise ValueError("EOF")
    return struct.unpack_from("<f",b,p)[0],p+4

def f64(b,p):
    if p+8 > len(b): raise ValueError("EOF")
    return struct.unpack_from("<d",b,p)[0],p+8

def string(b,p):
    n,p=u32(b,p)
    if p+n>len(b): raise ValueError("String fora do buffer")
    return b[p:p+n].decode("utf-8","replace"),p+n

def zz(v):
    return (v>>1)^-(v&1)

def inter_u32(b,n):
    if n==0:return []
    if len(b)<n*4:raise ValueError("Array intercalado inválido")
    return [
        struct.unpack(">I", bytes(b[i+j*n] for j in range(4)))[0]
        for i in range(n)
    ]

def inter_i32(b,n):
    return [zz(x) for x in inter_u32(b,n)]

def roblox_float_word_to_ieee(word):
    sign = word & 1
    ieee = (sign << 31) | (word >> 1)
    return struct.unpack(">f", struct.pack(">I", ieee))[0]

def floats(b,n):
    if n==0:return []
    if len(b)<n*4:raise ValueError("Float array inválido")
    out=[]
    for i in range(n):
        raw=bytes(b[i+j*n] for j in range(4))
        word=struct.unpack(">I", raw)[0]
        out.append(roblox_float_word_to_ieee(word))
    return out

def finite(x):
    return float(x) if isinstance(x,(int,float)) and math.isfinite(float(x)) else 0.0

def clean(x):
    if isinstance(x,float): return finite(x)
    if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
    if isinstance(x,list): return [clean(v) for v in x]
    return x

def chunks(data):
    if not data.startswith((b"<roblox!",b"<roblox")):
        raise ValueError("Cabeçalho RBXM inválido")
    p=32
    out=[]
    while p+16<=len(data):
        name=data[p:p+4].rstrip(b"\0").decode("ascii","ignore");p+=4
        cl=struct.unpack_from("<I",data,p)[0];p+=4
        ul=struct.unpack_from("<I",data,p)[0];p+=4
        p+=4
        if not name: break
        if cl==0:
            if p+ul>len(data): raise ValueError("Chunk inválido")
            payload=data[p:p+ul];p+=ul
        else:
            if p+cl>len(data): raise ValueError("Chunk comprimido inválido")
            c=data[p:p+cl];p+=cl
            payload=None
            try: payload=lz4.block.decompress(c,uncompressed_size=ul)
            except Exception: pass
            if payload is None:
                try:
                    import zstandard as zstd
                    payload=zstd.ZstdDecompressor().decompress(c,max_output_size=ul)
                except Exception: pass
            if payload is None: raise ValueError("Compressão desconhecida")
        out.append((name,payload))
        if name=="END":break
    return out

MATERIAL = {
256:"Plastic",272:"SmoothPlastic",288:"Neon",512:"Wood",528:"WoodPlanks",784:"Marble",788:"Basalt",800:"Slate",804:"CrackedLava",816:"Concrete",820:"Limestone",832:"Granite",836:"Pavement",848:"Brick",864:"Pebble",880:"Cobblestone",896:"Rock",912:"Sandstone",1040:"CorrodedMetal",1056:"DiamondPlate",1072:"Foil",1088:"Metal",1280:"Grass",1284:"LeafyGrass",1296:"Sand",1312:"Fabric",1328:"Snow",1344:"Mud",1360:"Ground",1376:"Asphalt",1392:"Salt",1536:"Ice",1552:"Glacier",1568:"Glass",1584:"ForceField",1792:"Air",2048:"Water",2304:"Cardboard",2305:"Carpet",2306:"CeramicTiles",2307:"ClayRoofTiles",2308:"RoofShingles",2309:"Leather",2310:"Plaster",2311:"Rubber"
}

SURFACE={0:"Smooth",1:"Glue",2:"Weld",3:"Studs",4:"Inlet",5:"Universal",6:"Hinge",7:"Motor"}

def enum_value(prop,v):
    if prop=="Material" and v in MATERIAL:
        return "Enum.Material."+MATERIAL[v]
    if prop in {"TopSurface","BottomSurface","LeftSurface","RightSurface","FrontSurface","BackSurface"} and v in SURFACE:
        return "Enum.SurfaceType."+SURFACE[v]
    return v

def prop(t,b,p,n,name):
    if t==1:
        a=[]
        for _ in range(n):
            v,p=string(b,p);a.append(v)
        return a,p
    if t==2:
        if p+n>len(b):raise ValueError("Bool inválido")
        return [b[p+i]!=0 for i in range(n)],p+n
    if t==3:
        q=n*4;return inter_i32(b[p:p+q],n),p+q
    if t==4:
        q=n*4;return floats(b[p:p+q],n),p+q
    if t==5:
        a=[]
        for _ in range(n):v,p=f64(b,p);a.append(finite(v))
        return a,p
    if t==6:
        s=floats(b[p:p+n*4],n);p+=n*4
        o=inter_i32(b[p:p+n*4],n);p+=n*4
        return [{"Scale":finite(s[i]),"Offset":o[i]} for i in range(n)],p
    if t==7:
        sx=floats(b[p:p+n*4],n);p+=n*4
        sy=floats(b[p:p+n*4],n);p+=n*4
        ox=inter_i32(b[p:p+n*4],n);p+=n*4
        oy=inter_i32(b[p:p+n*4],n);p+=n*4
        return [
            {
                "X":{
                    "Scale":finite(sx[i]),
                    "Offset":ox[i]
                },
                "Y":{
                    "Scale":finite(sy[i]),
                    "Offset":oy[i]
                }
            }for i in range(n)],p
    if t==0x0B:
        q=n*4;a=inter_u32(b[p:p+q],n)
        return [enum_value(name,v) for v in a],p+q
    if t==0x0C:
        r=floats(b[p:p+n*4],n);p+=n*4
        g=floats(b[p:p+n*4],n);p+=n*4
        bl=floats(b[p:p+n*4],n);p+=n*4
        return [{"R":finite(r[i]),"G":finite(g[i]),"B":finite(bl[i])} for i in range(n)],p
    if t==0x0D:
        x=floats(b[p:p+n*4],n);p+=n*4
        y=floats(b[p:p+n*4],n);p+=n*4
        return [{"X":finite(x[i]),"Y":finite(y[i])} for i in range(n)],p
    if t==0x0E:
        x=floats(b[p:p+n*4],n);p+=n*4
        y=floats(b[p:p+n*4],n);p+=n*4
        z=floats(b[p:p+n*4],n);p+=n*4
        return [{"X":finite(x[i]),"Y":finite(y[i]),"Z":finite(z[i])} for i in range(n)],p
    if t == 0x10:
        ROTATION_IDS = {
            0x02: (0, 0, 0),
            0x03: (0, 90, 0),
            0x05: (0, 180, 0),
            0x06: (0, -90, 0),
            0x07: (0, 180, 90),
            0x09: (0, 90, 90),
            0x0A: (0, 0, 90),
            0x0C: (0, -90, 90),
            0x0D: (-90, -90, 0),
            0x0E: (0, -90, 0),
            0x10: (90, -90, 0),
            0x11: (0, 90, 180),
            0x14: (0, 180, 0),
            0x15: (-90, 180, 0),
            0x17: (0, 0, 180),
            0x18: (90, 180, 0),
            0x19: (0, 0, -90),
            0x1B: (0, -90, -90),
            0x1C: (0, 180, -90),
            0x1E: (0, 90, -90),
            0x1F: (90, 90, 0),
            0x20: (0, 90, 0),
            0x22: (-90, 90, 0),
            0x23: (0, -90, 180)
        }
        rotations = []
        for _ in range(n):
            rot_id = b[p]
            p += 1
            if rot_id == 0:
                vals = floats(b[p:p+36],9)
                p += 36
                r00,r01,r02 = vals[0],vals[1],vals[2]
                r10,r11,r12 = vals[3],vals[4],vals[5]
                r20,r21,r22 = vals[6],vals[7],vals[8]
                sy = math.sqrt(r00*r00 + r10*r10)
                if sy > 1e-6:
                    rx = math.atan2(r21,r22)
                    ry = math.atan2(-r20,sy)
                    rz = math.atan2(r10,r00)
                else:
                    rx = math.atan2(-r12,r11)
                    ry = math.atan2(-r20,sy)
                    rz = 0.0
                rotations.append({
                    "X":finite(math.degrees(rx)),
                    "Y":finite(math.degrees(ry)),
                    "Z":finite(math.degrees(rz)),
                    "Rotation_ID":0
                })
            else:
                rot = ROTATION_IDS.get(rot_id)
                rotations.append({
                    "X":rot[0] or 0,
                    "Y":rot[1] or 0,
                    "Z":rot[2] or 0,
                    "Rotation_ID":rot_id
                })
        x = floats(b[p:p+n*4],n)
        p += n*4
        y = floats(b[p:p+n*4],n)
        p += n*4
        z = floats(b[p:p+n*4],n)
        p += n*4
        resultado = []
        for i in range(n):
            resultado.append({
                "Position":{
                    "X":finite(x[i]),
                    "Y":finite(y[i]),
                    "Z":finite(z[i])
                },
                "Rotation":rotations[i]
            })
        return resultado,p
    if t==0x12:
        q=n*4;a=inter_u32(b[p:p+q],n)
        return [enum_value(name,v) for v in a],p+q
    if t==0x13:
        q=n*4;d=inter_i32(b[p:p+q],n);a=[];cur=0
        for x in d:
            cur+=x;a.append(None if cur==-1 else cur)
        return a,p+q
    if t==0x14:
        a=[]
        for _ in range(n):
            x,y,z=struct.unpack_from("<hhh",b,p);p+=6;a.append({"X":x,"Y":y,"Z":z})
        return a,p
    if t==0x17:
        a=[]
        for _ in range(n):
            lo,p=f32(b,p);hi,p=f32(b,p);a.append({"Min":finite(lo),"Max":finite(hi)})
        return a,p
    if t==0x18:
        x0=floats(b[p:p+n*4],n);p+=n*4
        y0=floats(b[p:p+n*4],n);p+=n*4
        x1=floats(b[p:p+n*4],n);p+=n*4
        y1=floats(b[p:p+n*4],n);p+=n*4
        return [{"Min":{"X":finite(x0[i]),"Y":finite(y0[i])},"Max":{"X":finite(x1[i]),"Y":finite(y1[i])}} for i in range(n)],p
    if t == 0x20:
        a = []
        for _ in range(n):
            family, p = string(b, p)
            if p + 3 > len(b):
                raise ValueError("FontFace inválido")
            weight = struct.unpack_from("<H", b, p)[0]
            p += 2
            style, p = u8(b, p)
            cached_face_id, p = string(b, p)
            a.append({
                "Family": family,
                "Weight": weight,
                "Style": style,
                "CachedFaceId": cached_face_id
            })
        return a, p
    if t==0x1A:
        r=b[p:p+n];p+=n;g=b[p:p+n];p+=n;bl=b[p:p+n];p+=n
        return [{"R":r[i]/255,"G":g[i]/255,"B":bl[i]/255} for i in range(n)],p
    if t==0x1B:
        q=n*8
        if len(b)-p<q: raise ValueError("Int64 inválido")
        vals=[]
        for i in range(n):
            raw=bytes(b[p+i+j*n] for j in range(8))
            word=struct.unpack(">Q",raw)[0]
            vals.append((word>>1) ^ -(word&1))
        return vals,p+q
    raise ValueError("Tipo PROP não implementado: 0x%02X"%t)

def parse_rbxm(data):
    ch=chunks(data); classes={}; objects={}
    for name,b in ch:
        if name!="INST":continue
        p=0;cid,p=u32(b,p);cn,p=string(b,p);_,p=u8(b,p);n,p=u32(b,p)
        refs=inter_i32(b[p:p+n*4],n);cur=0;rr=[]
        for d in refs:cur+=d;rr.append(cur)
        classes[cid]={"ClassName":cn,"Refs":rr}
        for r in rr:
            objects[r]={"Instance":cn,"Properties":{"Name":cn,"ClassName":cn,"Referent":r},"Children":{},"Script":None}
    for name,b in ch:
        if name!="PROP":continue
        try:
            p=0;cid,p=u32(b,p);pn,p=string(b,p)
            if pn:
                pn=pn[0].upper()+pn[1:]
            if pn=="Color3uint8":
                pn="Color"
            if pn == "Font":
                q = n * 4
                valores = inter_u32(b[p:p+q], n)
                return [font_enum(v) for v in valores], p + q
            if pn:
                pn=pn[0].upper()+pn[1:]
            t,p=u8(b,p)
            c=classes.get(cid)
            if not c:continue
            vals,_=prop(t,b,p,len(c["Refs"]),pn)
            for i,r in enumerate(c["Refs"]):
                if r not in objects:continue
                objects[r]["Properties"][pn]=vals[i]
                if pn=="Source" and isinstance(vals[i],str):objects[r]["Script"]=vals[i]
        except Exception as e: print("[PROP]",e)
    relations=[]
    for name,b in ch:
        if name!="PRNT":continue
        try:
            p=0;_,p=u8(b,p);n,p=u32(b,p);q=n*4
            cr=inter_i32(b[p:p+q],n);p+=q;pr=inter_i32(b[p:p+q],n)
            ca=[];cur=0
            for x in cr:cur+=x;ca.append(cur)
            pa=[];cur=0
            for x in pr:cur+=x;pa.append(cur)
            relations+=list(zip(ca,pa))
        except Exception as e:print("[PRNT]",e)
    has_parent=set()
    for child,parent in relations:
        c=objects.get(child);p=objects.get(parent)
        if not c or not p:continue
        nm=c["Properties"].get("Name",c["Instance"]);key=nm;i=2
        while key in p["Children"]:key=f"{nm}_{i}";i+=1
        p["Children"][key]=c;has_parent.add(child)
    roots={}
    for r,o in objects.items():
        if r in has_parent:continue
        nm=o["Properties"].get("Name",o["Instance"]);key=nm;i=2
        while key in roots:key=f"{nm}_{i}";i+=1
        roots[key]=o
    if t == 1:
        a = []
        for _ in range(n):
            v,p = string(b,p)
            a.append(v)
        return a,p
    return roots

def strip_refs(x):
    if isinstance(x,dict):return {k:strip_refs(v) for k,v in x.items() if k!="Referent"}
    if isinstance(x,list):return [strip_refs(v) for v in x]
    return x

@app.route("/carregarasset",methods=["GET","POST"])
def carregarasset():
    try:
        body=request.get_json(silent=True) or {}
        asset_id=request.args.get("assetId") or request.args.get("id") or body.get("assetId")
        if not asset_id:return jsonify({"erro":"Asset ID nao informado"}),400
        if not API_KEY:return jsonify({"erro":"ROBLOX_API_KEY não configurada"}),500
        h={"User-Agent":"Roblox/WinInet","Accept":"*/*","x-api-key":API_KEY}
        r=requests.get("https://apis.roblox.com/asset-delivery-api/v1/assetId/"+str(asset_id),headers=h,timeout=30)
        try:d=r.json()
        except Exception:return jsonify({"erro":"Roblox retornou JSON inválido","status":r.status_code}),502
        if r.status_code>=400:return jsonify({"erro":"Roblox recusou o asset","status":r.status_code,"detalhes":d}),r.status_code
        url=None
        items=d if isinstance(d,list) else [d]
        for item in items:
            if isinstance(item,dict):
                locs=item.get("locations") or []
                if locs and isinstance(locs[0],dict):url=locs[0].get("location")
                if not url:url=item.get("location")
                if url:break
        if not url:return jsonify({"erro":"Asset nao encontrado","detalhes":d}),404
        fr=requests.get(url,headers={"User-Agent":"Roblox/WinInet","Accept":"*/*","Accept-Encoding":"identity"},timeout=120)
        fr.raise_for_status();raw=fr.content
        services={}
        if raw.startswith((b"<roblox!",b"<roblox")):
            services["Workspace"]={"Instance":"Workspace","Properties":{"Name":"Workspace","ClassName":"Workspace"},"Children":strip_refs(parse_rbxm(raw)),"Script":None}
        else:
            import xml.etree.ElementTree as ET
            root=ET.fromstring(raw)
            def xml_item(e):
                cls=e.attrib.get("class","Folder");name=e.attrib.get("referent",cls);props={"Name":name,"ClassName":cls};children={};script=None
                for x in e:
                    if x.tag=="Properties":
                        for p in x:
                            v=p.text or ""
                            if p.tag=="bool":v=v.lower()=="true"
                            props[p.attrib.get("name",p.tag)]=v
                            if p.attrib.get("name",p.tag)=="Source" and isinstance(v,str):script=v
                    elif x.tag=="Item":
                        child=xml_item(x);nm=child["Properties"].get("Name",child["Instance"]);key=nm;i=2
                        while key in children:key=f"{nm}_{i}";i+=1
                        children[key]=child
                return {"Instance":cls,"Properties":props,"Children":children,"Script":script}
            for item in root.findall("Item"):
                x=xml_item(item);services[x["Properties"].get("Name",x["Instance"])]=x
        answer=clean({"sucesso":True,"asset_id":str(asset_id),"download_url":url,"services":services})
        return app.response_class(json.dumps(answer,ensure_ascii=False,allow_nan=False,separators=(",",":")),200,mimetype="application/json")
    except requests.RequestException as e:return jsonify({"erro":"Erro ao acessar Roblox","detalhes":str(e)}),502
    except Exception as e:
        print("[carregarasset]",repr(e))
        return jsonify({"erro_python":str(e)}),500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
