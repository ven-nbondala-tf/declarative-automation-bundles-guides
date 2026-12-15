from databricks.bundles.core import Bundle, Resources, load_resources_from_current_package_module


def load_resources(bundle: Bundle) -> Resources:
    """Load every Job, Pipeline and other resource defined in this package."""
    return load_resources_from_current_package_module()
