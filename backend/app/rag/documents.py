from pydantic import Field

from .schemas import Category, Extraction, ScientificItem, StrictModel


class SelectedItem(StrictModel):
    quote_id: int
    category: Category
    text: str = Field(min_length=1, max_length=300)
    value: str | None = None


class SelectedItems(StrictModel):
    items: list[SelectedItem] = Field(max_length=4)


def source_snippets(text: str, max_length: int = 220) -> list[str]:
    snippets = []
    start = 0
    while start < len(text):
        end = min(start + max_length, len(text))
        boundary = text.rfind(' ', start + max_length // 2, end)
        if boundary > start:
            end = boundary
        snippet = text[start:end].strip()
        if len(snippet) >= 5:
            snippets.append(snippet)
        start = end
    return snippets


def validate_extraction(extraction, pages):
    lookup = {page.number: page.text for page in pages}
    for item in extraction.items:
        if item.page not in lookup or item.quote not in lookup[item.page]:
            raise ValueError('Extraction evidence must be a literal quote on its cited page')
    return extraction


def extract(llm, paper, pages):
    # Select source snippets instead of asking the model to reproduce long literal quotes.
    # The server attaches the original PDF text, so unsupported quote text cannot be saved.
    items, usage = [], []
    for page in pages:
        for start in range(0,len(page.text),1000):
            snippets = source_snippets(page.text[start:start+1000])
            if not snippets: continue
            result, used = llm.generate(
                SelectedItems,
                'Select at most four important scientific facts explicitly supported by a numbered snippet. '
                'Use a supplied quote_id. Keep text brief. Return items=[] if none are supported.',
                {'page':page.number,'snippets':[{'id':i,'text':quote} for i,quote in enumerate(snippets)]},
            )
            invalid_ids = 0
            for candidate in result.items:
                if not 0 <= candidate.quote_id < len(snippets):
                    invalid_ids += 1
                    continue
                items.append(ScientificItem(category=candidate.category,text=candidate.text,value=candidate.value,
                                            page=page.number,quote=snippets[candidate.quote_id]))
            usage.append({**used,'discarded_invalid_quote_ids':invalid_ids})
    # Stable deduplication; preserve existing reviewed extraction as a separate version.
    unique = {(i.category,i.page,i.text):i for i in items}
    result = Extraction(items=list(unique.values())[:100])
    validate_extraction(result,pages)
    return result, usage
