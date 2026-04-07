from app.config import AppConfig
from app.services.apple_site_service import AppleSiteService


MACBOOK_AIR_SAMPLE_HTML = """
<!doctype html>
<html>
  <head>
    <title>Buy MacBook Air - Apple (IN)</title>
    <script type="application/ld+json">
      {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": "MacBook Air",
        "url": "https://www.apple.com/in/shop/buy-mac/macbook-air",
        "offers": [
          {
            "@type": "AggregateOffer",
            "lowPrice": 119900.00,
            "highPrice": 354700.00,
            "priceCurrency": "INR"
          }
        ]
      }
    </script>
  </head>
  <body>
    <div class="details">MacBook Air, 13", M5 Chip, 10-core CPU, 8-core GPU, Midnight, 16GB memory, 512GB storage</div>
    <div class="details">MacBook Air, 15", M5 Chip, 10-core CPU, 10-core GPU, Sky Blue, 24GB memory, 1TB storage</div>
    <script>
      window.pageLevelData = {
        productSelectionData: {
          "mainSections": [
            {
              "formFieldName": "chassis-dimensionScreensize",
              "header": "<span>Model. </span><span class=\\"as-subheading\\">Choose your size.</span>"
            }
          ],
          "configSections": [
            {
              "formFieldName": "memory-dimensionMemory",
              "header": "Unified Memory"
            },
            {
              "formFieldName": "storage-dimensionCapacity",
              "header": "SSD Storage"
            }
          ],
          "chassis-dimensionScreensize": {
            "variantOrder": ["13inch", "15inch"],
            "13inch": { "header": "13\\"" },
            "15inch": { "header": "15\\"" }
          },
          "configDisplayValues": {
            "memory-dimensionMemory": {
              "variantOrder": ["16gb", "24gb", "32gb"],
              "16gb": { "header": "16GB" },
              "24gb": { "header": "24GB" },
              "32gb": { "header": "32GB" }
            },
            "storage-dimensionCapacity": {
              "variantOrder": ["512gb", "1tb", "2tb", "4tb"],
              "512gb": { "header": "512GB" },
              "1tb": { "header": "1TB" },
              "2tb": { "header": "2TB" },
              "4tb": { "header": "4TB" }
            }
          }
        }
      };
    </script>
  </body>
</html>
"""


def build_config() -> AppConfig:
    return AppConfig(
        app_host="127.0.0.1",
        app_port=8000,
        lm_studio_base_url="http://127.0.0.1:1234/v1",
        lm_studio_model_name="qwen3-8b-4bit-mlx",
        lm_studio_api_key="lm-studio",
        request_timeout_seconds=20,
        apple_base_url="https://www.apple.com/in/",
        api_cors_origins=("http://localhost:5173",),
        agent_temperature=0.1,
        agent_max_tokens=900,
        user_agent="test-agent",
    )


def test_extract_buy_page_product() -> None:
    service = AppleSiteService(build_config())
    extracted = service.extract_page(
        url="https://www.apple.com/in/shop/buy-mac/macbook-air",
        html=MACBOOK_AIR_SAMPLE_HTML,
        expected_product_name="MacBook Air",
    )

    assert extracted.products[0].product_name == "MacBook Air"
    assert extracted.products[0].visible_starting_price == "₹1,19,900.00"
    assert any("Unified Memory" in option for option in extracted.products[0].visible_configuration_options)
    assert any("SSD Storage" in option for option in extracted.products[0].visible_configuration_options)
    assert not extracted.missing_fields
