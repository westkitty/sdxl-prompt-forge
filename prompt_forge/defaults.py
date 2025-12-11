from .models import CategoryType

DEFAULT_CATEGORIES = [
    {
        "name": "Subject (Male)", 
        "type": CategoryType.SUBJECT,
        "entries": [
            "rugged warrior, scarred skin", "cybernetic mercenary, glowing implants", "victorian gentleman, velvet suit", 
            "ethereal elven prince, silver hair", "gritty mechanic, grease stains", "high-tech astronaut, sleek suit",
            "noir detective, fedora, shadow", "muscular barbarian, fur cloak", "dark wizard, rune robes", 
            "modern ceo, sharp suit", "street punk, neon hair", "tactical swat officer, full gear",
            "ancient gladiator, bronze armor", "mysterious rogue, hood obscuring face", "royal king, golden crown",
            "viking jarl, braided beard", "sci-fi hacker, neural interface", "wild west outlaw, poncho",
            "demon hunter, leather trenchcoat", "paladin, shining plate armor", "monk, saffron robes",
            "surfer, sun-bleached hair", "biker, leather jacket, tattoos", "samurai, katana, traditional armor",
            "ninja, midnight blue gi", "cowboy, dusty duster", "pilot, bomber jacket, aviators",
            "doctor, pristine white coat", "firefighter, soot-covered", "artist, paint-splattered apron",
            "musician, guitar, rock style", "athlete, sportswear, sweat"
        ]
    },
    {
        "name": "Body Archetype",
        "type": CategoryType.SUBJECT,
        "entries": [
            "lean athletic build", "massive bodybuilder physique", "slender and elegant", "stocky and broad-shouldered",
            "wiry and toned", "heavyweight imposing frame", "chiseled marble sculpture definition", "bear-mode distinct muscle",
            "agile runner's physique", "swimmer's v-taper", "powerlifter bulk", "lanky and tall",
            "compact and muscular", "defined abs and obliques", "broad chest, narrow waist", "thick muscular neck",
            "veiny forearms", "strong legs", "soft yet strong", "towering height",
            "graceful posture", "rigid military stance", "relaxed slouch", "dynamic action pose",
            "coiled ready-to-strike pose", "regal bearing", "imposing silhouette", "shredded definition",
            "bulky mass monster", "average dad bod", "fitness model aesthetic", "heroic proportions"
        ]
    },
    {
        "name": "Face & Expression",
        "type": CategoryType.STYLE,
        "entries": [
            "stoic gaze", "intense staring eyes", "smirking confidently", "laughing joyfully",
            "melancholic expression", "angry scowl", "surprised eyes wide", "seductive half-lidded gaze",
            "determined jaw set", "weary tired eyes", "peaceful closed eyes", "winking playfully",
            "screaming in rage", "thoughtful looking away", "bored expression", "focused concentration",
            "compassionate soft smile", "arrogant sneer", "fearful wide-eyed", "hopeful looking up",
            "sharp cheekbones", "square jawline", "stubble beard", "full thick beard",
            "clean shaven", "handlebar mustache", "facial scars", "freckles across nose",
            "piercing blue eyes", "warm brown eyes", "glowing supernatural eyes", "heterochromia"
        ]
    },
    {
        "name": "Environment",
        "type": CategoryType.ENVIRONMENT,
        "entries": [
            "neon-lit cyberpunk alleyway", "ancient crumbling stone ruins", "sprawling futuristic space station",
            "cozy wood-paneled study", "misty pine forest at dawn", "bustling crowded city street",
            "quiet zen garden", "stormy ocean cliffside", "vast desert dunes under twin suns",
            "underwater coral city", "floating islands in the sky", "industrial factory floor",
            "high-tech laboratory", "medieval castle throne room", "dusty western saloon",
            "lush tropical jungle", "arctic ice cave", "volcanic crater rim",
            "post-apocalyptic wasteland", "luxurious penthouse apartment", "subway station at midnight",
            "abandoned cathedral", "blooming cherry blossom park", "creepy haunted mansion",
            "glittering crystal cavern", "mars colony habitat", "inside a moving train",
            "rooftop overlooking city", "secret underground bunker", "magical library with flying books",
            "serene mountain lake", "chaotic battlefield"
        ]
    },
    {
        "name": "Lighting",
        "type": CategoryType.LIGHTING,
        "entries": [
            "soft volumetric fog", "dramatic rim lighting", "bioluminescent glow", "warm golden hour sunlight",
            "harsh film noir shadows", "colorful neon signage lighting", "candlelight flickering",
            "bright stadium floodlights", "ethereal moonlight", "cinematic teal and orange",
            "god rays through window", "studio softbox lighting", "firelight glow", "strobe lights",
            "underlit spooky lighting", "silhouette against bright background", "lens flare", "subsurface scattering",
            "glowing magical aura", "fluorescent office buzzing", "twilight blue hour", "sunrise pink and purple",
            "overcast diffuse light", "moody low key lighting", "high key bright lighting",
            "spotlight focused", "ambient occlusion heavy", "reflective metallic lighting",
            "caustics from water", "chiaroscuro contrast", "lantern light", "starlight weak illumination"
        ]
    },
    {
        "name": "Camera & Lens",
        "type": CategoryType.CAMERA,
        "entries": [
            "85mm portrait lens", "35mm street photography lens", "24mm wide angle", "200mm telephoto compression",
            "macro close-up details", "fisheye distortion", "shallow depth of field, bokeh", "deep focus everything sharp",
            "dutch angle tilt", "low angle heroic shot", "high angle looking down", "overhead bird's eye view",
            "camera shake motion blur", "long exposure light trails", "go-pro action shot", "cinematic anamorphic aspect ratio",
            "grainy film aesthetic", "digital sharp sensor", "vintage polaroid style", "sepia tone daguerreotype",
            "black and white high contrast", "vibrant saturated colors", "muted desaturated tones", "technicolor vintage",
            "drone aerial shot", "tracking shot", "handheld messy feel", "steadycam smooth",
            "over the shoulder shot", "point of view (POV)", "medium shot waist up", "close-up face only"
        ]
    },
    {
        "name": "Art Style",
        "type": CategoryType.STYLE,
        "entries": [
            "hyperrealistic 8k photography", "oil painting classic style", "digital concept art", "anime manga style",
            "watercolor splashy", "ink illustration noir", "3d render octane", "pixel art retro",
            "charcoal sketch", "Impressionist brushstrokes", "cyberpunk aesthetic", "steampunk brass and gears",
            "fantasy rpg illustration", "comic book cel shaded", "graffiti street art", "stained glass mosaic",
            "gothic horror style", "art deco geometric", "minimalist vector art", "surrealist dreamlike",
            "renaissance masterpiece", "ukiyo-e woodblock print", "vaporwave glitch art", "synthwave retrowave",
            "claymation stop motion", "papercut craft style", "blueprint schematic", "thermal camera vision",
            "x-ray skeletal", "double exposure artistic", "low poly aesthetic", "matte painting cinematic"
        ]
    },
    {
        "name": "Epic Scale Enhancements",
        "type": CategoryType.MODE_SPECIFIC,
        "entries": [
            "vast scale", "towering monoliths", "armies of thousands", "planetary horizon",
            "gigantic structures", "cosmic background", "nebula clouds", "infinite repetition",
            "mega-city blocks", "mountain sized beast", "tiny human figure for scale", "colossal explosion",
            "orbital view", "galaxy spanning", "time lapse star trails", "cataclysmic event",
            "creation of worlds", "god-like perspective", "epic panoramic stitch", "imax format",
            "grand canyon size", "skyscraper height", "ocean depth", "storm front approaching",
            "eclipse of the sun", "supernova", "black hole accretion disk", "dyson sphere",
            "ringworld habitat", "space elevator", "floating continent", "world tree"
        ]
    },
    {
        "name": "Intimacy & Mood (Male Focus)",
        "type": CategoryType.MODE_SPECIFIC,
        "entries": [
            "intimate tension", "close proximity", "mutual gaze", "emotional vulnerability",
            "gentle touch", "protective embrace", "whispering secrets", "shared laughter",
            "quiet moment", "morning after cuddles", "romantic dinner", "shared bath (non-explicit)",
            "fixing tie", "leaning against wall together", "roughhousing play", "forehead against forehead",
            "hand on shoulder", "back to back trust", "sleeping peaceful", "waking up",
            "crying comfort", "injured tending wounds", "training sparring", "sharing a drink",
            "watching sunset", "rainy day indoors", "fireplace warmth", "cooking together",
            "reading side by side", "playing video games", "driving silence", "deep conversation"
        ]
    }
]
