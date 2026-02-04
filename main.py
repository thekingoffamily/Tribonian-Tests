import os
import sys
import importlib.util
from pathlib import Path
from dotenv import load_dotenv
from app.providers.base import BaseProvider
from app.providers.vision import VisionProvider
from app.utils.file_scanner import FileScanner
from app.utils.logger import setup_logger
from app.agents.file_router import FileRouterAgent

load_dotenv()
logger = setup_logger("tribonian.main")


def load_provider(provider_name: str, **kwargs) -> BaseProvider:
    logger.info(f"Loading provider: {provider_name}")
    providers_dir = Path(__file__).parent / "app" / "providers"

    possible_files = [
        providers_dir / f"{provider_name.lower()}.py",
        providers_dir / f"{provider_name.lower()}_provider.py"
    ]

    provider_file = None
    for pf in possible_files:
        if pf.exists():
            provider_file = pf
            break

    if not provider_file:
        logger.error(f"Provider file not found. Tried: {[str(p) for p in possible_files]}")
        raise ValueError(f"Provider {provider_name} not found")

    spec = importlib.util.spec_from_file_location(
        f"providers.{provider_name.lower()}",
        provider_file
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    all_classes = [name for name in dir(module) if name.endswith('Provider') and not name.startswith('_')]
    logger.debug(f"Found provider classes: {all_classes}")

    provider_name_lower = provider_name.lower()
    provider_class = None

    for class_name in all_classes:
        if class_name.lower().replace('provider', '') == provider_name_lower:
            provider_class = getattr(module, class_name)
            logger.info(f"Found provider class: {class_name}")
            break

    if not provider_class:
        logger.error(f"Provider class not found for '{provider_name}'. Available: {', '.join(all_classes)}")
        raise ValueError(f"Provider class not found for '{provider_name}'. Available: {', '.join(all_classes)}")

    logger.info(f"Provider {provider_name} loaded successfully")
    return provider_class(**kwargs)


def generate_folder_summary(folder_path: str, provider: BaseProvider, api_key: str = None, vision_provider_type: str = None) -> str:
    logger.info(f"Starting folder summary generation for: {folder_path}")
    scanner = FileScanner(folder_path)
    file_paths = scanner.scan()
    logger.info(f"Found {len(file_paths)} files to process")

    if not file_paths:
        logger.warning("No files found to summarize")
        return "No files found to summarize."

    vision_provider = VisionProvider(
        provider_type=vision_provider_type or os.getenv("VISION_PROVIDER", "g4f"),
        api_key=api_key or os.getenv("OPENROUTER_API_KEY")
    )
    logger.info(f"Using vision provider: {vision_provider_type or os.getenv('VISION_PROVIDER', 'g4f')}")

    router = FileRouterAgent(vision_provider=vision_provider)
    root_path = Path(folder_path)
    logger.info("Processing files with router agent")
    processed_files = router.process_files(file_paths, root_path)
    logger.info(f"Processed {len(processed_files)} files")

    combined_content = "\n\n".join([
        f"=== {path} ===\n{content}"
        for path, content in sorted(processed_files.items(), key=lambda x: str(x[0]))
    ])

    logger.info("Generating summary with provider")
    summary = provider.generate_summary(combined_content)
    logger.info("Summary generation completed")
    return summary


def main():
    logger.info("Starting Tribonian application")
    if len(sys.argv) < 2:
        data_dir = Path(__file__).parent / "data"
        folder_path = str(data_dir)
        logger.info(f"Using default data directory: {folder_path}")
    else:
        folder_path = sys.argv[1]
        logger.info(f"Using provided folder path: {folder_path}")

    provider_name = sys.argv[2] if len(sys.argv) > 2 else os.getenv("DEFAULT_PROVIDER", "g4f")
    logger.info(f"Using provider: {provider_name}")

    if not os.path.isdir(folder_path):
        logger.error(f"Invalid directory: {folder_path}")
        print(f"Error: {folder_path} is not a valid directory")
        sys.exit(1)

    try:
        api_key = os.getenv("OPENROUTER_API_KEY")
        vision_provider_type = os.getenv("VISION_PROVIDER", "g4f")

        if provider_name == "openrouter":
            provider = load_provider(provider_name, api_key=api_key)
        else:
            provider = load_provider(provider_name)

        summary = generate_folder_summary(folder_path, provider, api_key=api_key, vision_provider_type=vision_provider_type)
        print(summary)
        logger.info("Application completed successfully")
    except Exception as e:
        logger.exception(f"Application error: {e}")
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
