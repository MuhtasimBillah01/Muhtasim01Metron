from typing import Dict, Type, Any
from .base_indicator import BaseIndicator

class IndicatorFactory:
    """
    Singleton Factory for registering and instantiating indicators dynamically.
    Ensures 1000% modularity. No hardcoded if/else chains.
    """
    
    _registry: Dict[str, Type[BaseIndicator]] = {}
    
    @classmethod
    def register(cls, name: str):
        """
        Decorator to register a new indicator class.
        Usage:
            @IndicatorFactory.register('EMA')
            class EMAIndicator(BaseIndicator):
                ...
        """
        def wrapper(indicator_class: Type[BaseIndicator]):
            if not issubclass(indicator_class, BaseIndicator):
                raise ValueError(f"Class {indicator_class.__name__} must inherit from BaseIndicator")
            cls._registry[name.upper()] = indicator_class
            return indicator_class
        return wrapper
        
    @classmethod
    def get_indicator(cls, name: str, **kwargs) -> BaseIndicator:
        """
        Instantiate an indicator by name.
        
        Args:
            name: The registered name of the indicator.
            **kwargs: Parameters for the indicator (e.g., period=14).
            
        Returns:
            BaseIndicator instance.
        """
        name = name.upper()
        if name not in cls._registry:
            raise ValueError(f"Indicator '{name}' not found in registry. Registered: {list(cls._registry.keys())}")
        
        return cls._registry[name](**kwargs)
