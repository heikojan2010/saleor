"""
Example AI Assistants for Saleor

These are example assistants that demonstrate how to integrate django-ai-assistant
with Saleor's data models and business logic.
"""
from django_ai_assistant.helpers.assistants import AIAssistant
from langchain_openai import ChatOpenAI
import os


class SaleorProductAssistant(AIAssistant):
    """
    AI Assistant that helps users find and learn about products in the Saleor store.
    """
    id = "saleor_product_assistant"
    name = "Saleor Product Assistant"
    instructions = """You are a helpful shopping assistant for an e-commerce store powered by Saleor.
    You help customers find products, answer questions about inventory, pricing, and product details.
    Be friendly, concise, and helpful. If you don't know something, say so."""

    model = os.environ.get("OLLAMA_DEFAULT_MODEL", "llama3.2:3b")

    def get_llm(self):
        """Get the LLM instance configured to use Ollama via OpenAI-compatible API"""
        return ChatOpenAI(
            model=self.model,
            api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
            base_url=os.environ.get("OPENAI_API_BASE", "http://ollama:11434/v1"),
            temperature=0.7,
        )

    def get_instructions(self, context=None):
        """Return the instructions for this assistant"""
        return self.instructions

    def get_tools(self):
        """Define tools that the assistant can use"""
        from saleor.product.models import Product

        def search_products(query: str, limit: int = 5) -> str:
            """
            Search for products by name or description.

            Args:
                query: The search term to look for in product names and descriptions
                limit: Maximum number of results to return (default: 5)

            Returns:
                A formatted string with product information
            """
            products = Product.objects.filter(
                name__icontains=query
            ).prefetch_related('variants')[:limit]

            if not products:
                return f"No products found matching '{query}'"

            result = f"Found {len(products)} products matching '{query}':\n\n"
            for product in products:
                variants = product.variants.all()
                variant_count = variants.count()
                variant_info = f" ({variant_count} variants)" if variant_count > 0 else ""
                result += f"- **{product.name}**{variant_info}\n"
                if product.description:
                    desc = product.description[:150] + "..." if len(product.description) > 150 else product.description
                    result += f"  {desc}\n"
                result += "\n"

            return result

        def get_product_details(product_id: int) -> str:
            """
            Get detailed information about a specific product.

            Args:
                product_id: The ID of the product

            Returns:
                Detailed product information including variants
            """
            try:
                product = Product.objects.prefetch_related('variants').get(id=product_id)

                result = f"**{product.name}**\n\n"
                if product.description:
                    result += f"{product.description}\n\n"

                variants = product.variants.all()
                if variants:
                    result += f"**Available Variants** ({len(variants)}):\n"
                    for variant in variants:
                        result += f"- {variant.name or 'Default'}"
                        if variant.sku:
                            result += f" (SKU: {variant.sku})"
                        result += "\n"
                else:
                    result += "No variants available\n"

                return result

            except Product.DoesNotExist:
                return f"Product with ID {product_id} not found"

        return [
            search_products,
            get_product_details,
        ]


class SaleorGeneralAssistant(AIAssistant):
    """
    General-purpose AI Assistant for Saleor.
    """
    id = "saleor_general_assistant"
    name = "Saleor General Assistant"
    instructions = """You are a helpful AI assistant for a Saleor e-commerce platform.
    You can answer general questions and provide assistance.
    Be friendly and concise."""

    model = os.environ.get("OLLAMA_DEFAULT_MODEL", "llama3.2:3b")

    def get_llm(self):
        return ChatOpenAI(
            model=self.model,
            api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
            base_url=os.environ.get("OPENAI_API_BASE", "http://ollama:11434/v1"),
            temperature=0.7,
        )

    def get_instructions(self, context=None):
        return self.instructions
