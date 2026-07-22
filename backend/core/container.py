import logging
from typing import Dict, Any, Type, TypeVar

T = TypeVar('T')

class AppContainer:
    """
    1000% Modular Inversion of Control (IoC) Container.
    All services are resolved at runtime ensuring decoupled architecture.
    """
    _instances: Dict[Type, Any] = {}
    _providers: Dict[Type, Any] = {}

    @classmethod
    def register(cls, interface: Type[T], implementation: T) -> None:
        """Register a singleton instance."""
        cls._instances[interface] = implementation
        logging.getLogger(__name__).info(f"Registered {interface.__name__} in IoC Container.")

    @classmethod
    def register_factory(cls, interface: Type[T], factory_func) -> None:
        """Register a factory function that creates the instance on demand."""
        cls._providers[interface] = factory_func

    @classmethod
    def resolve(cls, interface: Type[T]) -> T:
        """Resolve a dependency."""
        if interface in cls._instances:
            return cls._instances[interface]
        if interface in cls._providers:
            instance = cls._providers[interface]()
            cls._instances[interface] = instance
            return instance
        raise ValueError(f"Dependency {interface.__name__} not found in IoC Container.")
