
import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'

function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false)

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `block py-2 transition ${
      isActive
        ? 'font-semibold text-orange-600'
        : 'text-gray-600 hover:text-orange-600'
    }`

  const closeMenu = () => setMenuOpen(false)

  return (
    <nav className="sticky top-0 z-50 bg-white shadow-sm">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">

        <Link
          to="/"
          onClick={closeMenu}
          className="text-2xl font-bold text-orange-600"
        >
          RestroFind<span className="text-gray-800">.</span>
        </Link>

        {/* Desktop Navigation */}
        <div className="hidden items-center gap-8 md:flex">
          <NavLink to="/" end className={linkClass}>
            Home
          </NavLink>

          <a
            href="/#restaurants"
            className="text-gray-600 transition hover:text-orange-600"
          >
            Restaurants
          </a>

          <a
            href="/#about"
            className="text-gray-600 transition hover:text-orange-600"
          >
            About
          </a>
        </div>

        <div className="hidden sm:block">
          <span className="text-sm text-gray-500">
            Compare. Save. Enjoy.
          </span>
        </div>

        {/* Mobile Menu Button */}
        <button
          onClick={() => setMenuOpen(!menuOpen)}
          className="rounded-lg p-2 text-2xl text-gray-700 hover:bg-orange-50 md:hidden"
          aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={menuOpen}
        >
          {menuOpen ? '✕' : '☰'}
        </button>
      </div>

      {/* Mobile Navigation */}
      {menuOpen && (
        <div className="border-t border-gray-100 bg-white px-5 py-4 shadow-md md:hidden">
          <NavLink to="/" end onClick={closeMenu} className={linkClass}>
            Home
          </NavLink>

          <a
            href="/#restaurants"
            onClick={closeMenu}
            className="block py-3 text-gray-600 hover:text-orange-600"
          >
            Restaurants
          </a>

          <a
            href="/#about"
            onClick={closeMenu}
            className="block py-3 text-gray-600 hover:text-orange-600"
          >
            About
          </a>

          <p className="mt-3 border-t border-gray-100 pt-4 text-sm text-gray-500">
            Compare. Save. Enjoy.
          </p>
        </div>
      )}
    </nav>
  )
}

export default Navbar
