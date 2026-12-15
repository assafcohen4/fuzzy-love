"""Original brick-toy avatars drawn locally. No real people or downloaded images."""


def avatar(seed):
    """Turn a profile's avatar number into a small drawing. This never affects fit."""
    shirts = ["#2454a4", "#d74632", "#3a816e", "#7755a1", "#d59724", "#337f99"]
    backs = ["#e5eaf4", "#f4e4da", "#e0ece3", "#ece2f3"]
    hair = ["#392a24", "#8a4c2c", "#242424", "#b98632"][seed % 4]
    hairstyles = ["M34 43V28Q33 15 60 18Q87 15 86 32L78 37V29L42 34V44Z",
                  "M34 43Q23 20 42 19Q40 8 54 15Q66 7 74 17Q96 14 86 43L78 30L42 33Z",
                  "M35 39V24Q59 9 85 24V37L70 27L40 31Z"]
    glasses = '<g fill="none" stroke="#292929" stroke-width="2"><rect x="40" y="40" width="17" height="12" rx="4"/><rect x="63" y="40" width="17" height="12" rx="4"/><path d="M57 44H63"/></g>' if seed % 3 == 0 else ""
    beard = '<path d="M43 56Q60 77 77 56L72 69Q60 77 48 69Z" fill="' + hair + '"/>' if seed % 4 == 1 else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="120" height="140" viewBox="0 0 120 140">
    <title>Fictional brick-toy person</title><rect width="120" height="140" rx="22" fill="{backs[seed % 4]}"/>
    <rect x="51" y="14" width="18" height="10" rx="3" fill="#e9ad23"/>
    <rect x="34" y="22" width="52" height="52" rx="12" fill="#ffd24c" stroke="#d5a42d"/>
    <path d="{hairstyles[seed % 3]}" fill="{hair}"/>
    <circle cx="48" cy="46" r="2.8"/><circle cx="72" cy="46" r="2.8"/>
    {beard}<path d="M49 58Q60 67 71 58" fill="none" stroke="#3c2b20" stroke-width="2.8" stroke-linecap="round"/>{glasses}
    <rect x="51" y="73" width="18" height="9" fill="#efbd39"/>
    <path d="M38 81H82L88 118H32Z" fill="{shirts[seed % 6]}"/>
    <path d="M37 83L22 96V114M83 83L98 96V114" fill="none" stroke="{shirts[seed % 6]}" stroke-width="13" stroke-linecap="round"/>
    <circle cx="22" cy="116" r="7" fill="#ffd24c"/><circle cx="98" cy="116" r="7" fill="#ffd24c"/>
    <path d="M35 118H57V137H35ZM63 118H85V137H63Z" fill="#293b59"/>
    <path d="M47 88L60 99L73 88" fill="none" stroke="white" stroke-opacity=".7" stroke-width="3"/>
    </svg>'''
