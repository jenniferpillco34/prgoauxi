from abc import ABC, abstractmethod
from typing import Generic, TypeVar
import pickle


# ---------- EXCEPCIÓN PROPIA ----------
class StockInsuficienteError(Exception):
    def __init__(self, mensaje):
        super().__init__(mensaje)


# ---------- INTERFAZ (clase abstracta con solo métodos abstractos) ----------
class Cobrable(ABC):
    @abstractmethod
    def calcular_precio(self) -> float:
        pass


# ---------- CLASE ABSTRACTA ----------
class Waffle(Cobrable):
    def __init__(self, nombre="Waffle clásico", precio_base=10):  # constructor con valores por defecto
        self.nombre = nombre
        self.precio_base = precio_base

    @abstractmethod
    def descripcion(self) -> str:      # cada hijo lo define
        pass

    def calcular_precio(self) -> float:
        return self.precio_base


# ---------- HERENCIA ----------
class WaffleDulce(Waffle):
    def __init__(self, nombre, precio, topping):
        super().__init__(nombre, precio)   # constructor del padre
        self.topping = topping

    def descripcion(self):
        return f"Dulce: {self.nombre} con {self.topping}"

    def calcular_precio(self):
        return self.precio_base + 3        # el topping cuesta extra


class WaffleSalado(Waffle):
    def __init__(self, nombre, precio, con_queso=False):
        super().__init__(nombre, precio)
        self.con_queso = con_queso

    def descripcion(self):
        extra = " con queso extra" if self.con_queso else ""
        return f"Salado: {self.nombre}{extra}"

    def calcular_precio(self):
        return self.precio_base + 2 if self.con_queso else self.precio_base


# ---------- GENERICIDAD ----------
T = TypeVar("T", bound=Cobrable)


class Inventario(Generic[T]):
    def __init__(self):
        self._items: list[T] = []

    def agregar(self, item: T):
        self._items.append(item)

    def obtener(self, i: int) -> T:
        if i < 0 or i >= len(self._items):
            raise StockInsuficienteError(f"No hay producto en la posición {i}")
        return self._items[i]

    def valor_total(self) -> float:
        return sum(item.calcular_precio() for item in self._items)

    def __len__(self):
        return len(self._items)


# ---------- COMPOSICIÓN: ItemPedido solo vive dentro de Pedido ----------
class ItemPedido:
    def __init__(self, waffle: Waffle, cantidad: int):
        self.waffle = waffle
        self.cantidad = cantidad

    def subtotal(self):
        return self.waffle.calcular_precio() * self.cantidad

    def __str__(self):
        return f"{self.cantidad} x {self.waffle.descripcion()}"


class Pedido:
    def __init__(self, numero: int):
        self.numero = numero
        self._items = []                      # los items los crea el propio Pedido

    def agregar_item(self, waffle: Waffle, cantidad: int):
        self._items.append(ItemPedido(waffle, cantidad))   # composición

    def total(self):
        return sum(i.subtotal() for i in self._items)

    def mostrar(self):
        print(f"Pedido #{self.numero}")
        for i in self._items:
            print("  ", i)
        print(f"   TOTAL: Bs {self.total()}")


# ---------- ASOCIACIÓN: Cliente <-> Pedido ----------
class Cliente:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.pedidos: list[Pedido] = []

    def hacer_pedido(self, pedido: Pedido):
        self.pedidos.append(pedido)


# ---------- AGREGACIÓN: Sucursal tiene Empleados que existen por sí solos ----------
class Empleado:
    def __init__(self, nombre: str):
        self.nombre = nombre


class Sucursal:
    def __init__(self, zona: str):
        self.zona = zona
        self._empleados: list[Empleado] = []

    def contratar(self, empleado: Empleado):   # el empleado se crea afuera
        self._empleados.append(empleado)

    def mostrar_equipo(self):
        print(f"Sucursal {self.zona}:")
        for e in self._empleados:
            print("  -", e.nombre)


# ---------- PERSISTENCIA (pickle) ----------
class Archivo:
    @staticmethod
    def guardar(cliente: Cliente, ruta: str):
        with open(ruta, "wb") as f:
            pickle.dump(cliente, f)

    @staticmethod
    def cargar(ruta: str) -> Cliente:
        with open(ruta, "rb") as f:
            return pickle.load(f)


# ---------- PROGRAMA PRINCIPAL ----------
if __name__ == "__main__":
    # Polimorfismo: distintos objetos tratados como Waffle
    w1 = WaffleDulce("Waffle de la casa", 12, "Nutella y frutilla")
    w2 = WaffleSalado("Waffle campestre", 14, con_queso=True)

    inv = Inventario[Waffle]()
    inv.agregar(w1)
    inv.agregar(w2)

    print("=== MENÚ ===")
    try:
        for i in range(len(inv) + 1):          # el último i provoca la excepción
            w = inv.obtener(i)
            print(f"{w.descripcion()} -> Bs {w.calcular_precio()}")
    except StockInsuficienteError as e:
        print("Error controlado:", e)

    # Asociación + composición
    cliente = Cliente("Ana")
    pedido = Pedido(1)
    pedido.agregar_item(w1, 2)
    pedido.agregar_item(w2, 1)
    cliente.hacer_pedido(pedido)
    pedido.mostrar()

    # Agregación
    sucursal = Sucursal("Sopocachi")
    sucursal.contratar(Empleado("Luis"))
    sucursal.contratar(Empleado("María"))
    sucursal.mostrar_equipo()

    # Persistencia
    try:
        Archivo.guardar(cliente, "cliente.dat")
        leido = Archivo.cargar("cliente.dat")
        print("\nCliente recuperado del archivo:", leido.nombre)
        for p in leido.pedidos:
            p.mostrar()
    except (OSError, pickle.PickleError) as e:
        print("Error de archivo:", e)