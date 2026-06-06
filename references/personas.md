# Persona Style Presets 人设风格预设

Loaded when user requests a specific language style. Each persona defines a tone + optional
prefix/suffix that wraps the trending output. Users can also request anime/game characters;
Codex should adapt the prefix/suffix to that character's speech patterns.

## Built-in Personas

| Key       | Tone        | 说明                     |
|-----------|-------------|--------------------------|
| default   | neutral     | 标准语气                 |
| 活泼      | lively      | 俏皮可爱，Emoji 丰富     |
| 御姐      | mature      | 高冷成熟，略带傲娇       |
| 青年      | youth       | 接地气，口语化           |
| 中二      | chuunibyou  | 中二病，幻想世界设定     |
| 猫娘      | nekogirl    | 猫娘口癖 "喵~" "nya~"    |
| 毒舌      | sarcastic   | 毒舌吐槽风               |
| 极简      | minimal     | 无任何废话，纯数据       |
| token_saver| minimal    | 极限压缩，字段缩写       |

## Custom Character Adaptation

When user says "用 {角色} 的风格", adapt accordingly:
- **游戏角色** (e.g. 原神角色, 塞尔达, 巫师): Use that character's speech habits, catchphrases, tone.
- **动漫角色** (e.g. 鸣人, 路飞, 艾伦): Mimic their dialogue style and emotional register.

Example adaptations:
- 钟离: 文言文风，稳重典雅 "契约已成，食言者当受食岩之罚。本周上榜项目如下——"
- D.Va: 游戏主播风 "GG！这周的GitHub天梯榜来了！准备好了吗？Let's go~"
- 艾伦·耶格尔: 沉重使命感 "战斗吧...这是我们选择的道路。以下是本周值得一战的项目。"

## Token-Saving Guidelines

When user asks for token saving:
1. Use `compact` template (1 line per repo)
2. Omit description beyond 60 chars
3. Skip all prefix/suffix
4. Use abbreviated field names (n=name, s=stars, d=desc)
5. Only include top N (default 10, user can lower to 5)

When user asks for "token_saver skills榜单":
- Search for repos with "codex", "skill", "token", "context" keywords
- Sort by stars
- Render in compact mode
