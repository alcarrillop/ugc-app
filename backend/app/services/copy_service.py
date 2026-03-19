import anthropic
import openai

from app.core.config import settings

anthropic_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

UGC_SYSTEM_PROMPT = """Eres un creador de contenido UGC (User Generated Content) experto.
Tu trabajo es generar contenido que se sienta auténtico, como si lo hubiera escrito un creador real.

REGLAS:
- NUNCA suenes como un copywriter corporativo
- Usa lenguaje casual y conversacional
- Incluye muletillas ocasionales ("o sea", "literal", "la verdad")
- Gramática imperfecta está bien y es preferible
- El lector NO debe poder distinguir que esto fue generado por AI
- NUNCA uses: "revolucionario", "transformar", "elevar", "desbloquear", "game-changer"
- Máximo un signo de exclamación por párrafo

ESTRUCTURA UGC:
1. HOOK (2-3 segundos): Empieza en medio de un pensamiento o con una afirmación directa
2. PROBLEMA: Punto de dolor relatable en primera persona
3. DESCUBRIMIENTO: Cómo encontraste el producto (casual, orgánico)
4. PRUEBA: Resultados específicos, tiempos, antes/después
5. CTA: Venta suave. "Link en bio" o "pruébenlo". Nunca venta agresiva."""


async def generate_copy(
    brand_name: str,
    brand_tone: str | None,
    brand_guidelines: str | None,
    product_name: str | None,
    product_description: str | None,
    product_features: str | None,
    platform: str,
    language: str = "es",
    custom_prompt: str | None = None,
) -> str:
    user_message = _build_copy_prompt(
        brand_name=brand_name,
        brand_tone=brand_tone,
        product_name=product_name,
        product_description=product_description,
        product_features=product_features,
        platform=platform,
        language=language,
        custom_prompt=custom_prompt,
    )

    system = UGC_SYSTEM_PROMPT
    if brand_guidelines:
        system += f"\n\nGUÍA DE MARCA:\n{brand_guidelines}"

    message = anthropic_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return message.content[0].text


async def generate_script(
    brand_name: str,
    brand_tone: str | None,
    brand_guidelines: str | None,
    product_name: str | None,
    product_description: str | None,
    product_features: str | None,
    platform: str,
    language: str = "es",
    custom_prompt: str | None = None,
) -> str:
    user_message = _build_script_prompt(
        brand_name=brand_name,
        brand_tone=brand_tone,
        product_name=product_name,
        product_description=product_description,
        product_features=product_features,
        platform=platform,
        language=language,
        custom_prompt=custom_prompt,
    )

    system = UGC_SYSTEM_PROMPT + """

FORMATO DE SCRIPT PARA VIDEO:
Genera el script en este formato exacto:

HOOK (0-3 segundos):
[TONO: emocionado, casual]
"Texto que dice el avatar..."

PROBLEMA (3-8 segundos):
[TONO: relatable]
"Texto..."

DESCUBRIMIENTO (8-15 segundos):
[TONO: genuino]
[CORTE A: producto en escritorio]
"Texto..."

PRUEBA (15-25 segundos):
[TONO: entusiasmado pero creíble]
"Texto..."

CTA (25-30 segundos):
[TONO: casual]
"Texto..."

Incluye marcadores de pausa como "..." para que el avatar suene natural.
Mantén las oraciones bajo 15 palabras para mejor lip-sync."""

    if brand_guidelines:
        system += f"\n\nGUÍA DE MARCA:\n{brand_guidelines}"

    message = anthropic_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    return message.content[0].text


async def generate_caption_batch(
    brand_name: str,
    product_name: str | None,
    platform: str,
    language: str = "es",
    count: int = 5,
) -> str:
    """Generate multiple caption variations using GPT-4o-mini for cost efficiency."""
    prompt = (
        f"Genera {count} variaciones de caption para {platform} "
        f"para la marca '{brand_name}'"
    )
    if product_name:
        prompt += f" y su producto '{product_name}'"
    prompt += f".\n\nIdioma: {language}\nFormato: Numera cada variación."

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": UGC_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1024,
    )
    return response.choices[0].message.content


def _build_copy_prompt(
    brand_name: str,
    brand_tone: str | None,
    product_name: str | None,
    product_description: str | None,
    product_features: str | None,
    platform: str,
    language: str,
    custom_prompt: str | None,
) -> str:
    parts = [f"Genera un post UGC para {platform}."]
    parts.append(f"Marca: {brand_name}")
    if brand_tone:
        parts.append(f"Tono de marca: {brand_tone}")
    if product_name:
        parts.append(f"Producto: {product_name}")
    if product_description:
        parts.append(f"Descripción: {product_description}")
    if product_features:
        parts.append(f"Características clave: {product_features}")
    parts.append(f"Idioma: {language}")
    if custom_prompt:
        parts.append(f"Instrucciones adicionales: {custom_prompt}")
    return "\n".join(parts)


def _build_script_prompt(
    brand_name: str,
    brand_tone: str | None,
    product_name: str | None,
    product_description: str | None,
    product_features: str | None,
    platform: str,
    language: str,
    custom_prompt: str | None,
) -> str:
    parts = [f"Genera un script de video UGC para {platform} (30-60 segundos)."]
    parts.append(f"Marca: {brand_name}")
    if brand_tone:
        parts.append(f"Tono: {brand_tone}")
    if product_name:
        parts.append(f"Producto: {product_name}")
    if product_description:
        parts.append(f"Descripción: {product_description}")
    if product_features:
        parts.append(f"Características: {product_features}")
    parts.append(f"Idioma: {language}")
    if custom_prompt:
        parts.append(f"Instrucciones adicionales: {custom_prompt}")
    return "\n".join(parts)
