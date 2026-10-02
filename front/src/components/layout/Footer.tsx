export default function Footer() {
  return (
    <footer className="mt-auto border-t border-gray-200 bg-gray-50">
      <div className="mx-auto max-w-6xl px-4 py-8">
        <div className="flex flex-col items-center gap-2 text-center">
          <p className="text-sm text-gray-500">
            Concejo Deliberante de Paso de los Libres — Madariaga 737, Paso de los Libres, Corrientes (W3400)
          </p>
          <p className="text-sm text-gray-500">
            WhatsApp: +54 9 3772 30-8480 | concejodeliberantelibres.gob.ar
          </p>
          <p className="text-sm text-gray-400">
            &copy; {new Date().getFullYear()} Todos los derechos reservados
          </p>
        </div>
      </div>
    </footer>
  )
}
