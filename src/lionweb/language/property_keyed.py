from typing import Any, TypeVar, cast

from lionweb.language.ikeyed import IKeyed

T = TypeVar("T", bound="IKeyed")


class PropertyKeyed(IKeyed[T]):
    """Mixin for M3 nodes whose key is stored in the ``key`` property.

    It must be combined with a class providing ``get_property_value`` and ``set_property_value``
    (such as ``M3Node``).
    """

    def get_key(self) -> str:
        return cast(str, cast(Any, self).get_property_value(property="key"))

    def set_key(self, key: str) -> T:
        cast(Any, self).set_property_value(property="key", value=key)
        return cast(T, self)

    @property
    def key(self):
        return cast(str, cast(Any, self).get_property_value(property="key"))

    @key.setter
    def key(self, new_value):
        cast(Any, self).set_property_value(property="key", value=new_value)
