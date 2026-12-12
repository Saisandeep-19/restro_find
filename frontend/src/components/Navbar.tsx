
import { Link, NavLink } from 'react-router-dom'

function Navbar() {
  return (
    <nav className="bg-white shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">

        <Link to="/" className="text-2xl font-bold text-orange-600">
          RestroFind<span className="text-gray-800">.</span>
        </Link>

        <div className="flex items-center gap-8">
          <NavLink
            to="/"
            className={({ isActive }) =>
              isActive
                ? 'text-orange-600 font-semibold'
                : 'text-gray-600 hover:text-orange-600'
            }
          >
            Home
          </NavLink>

          <a
            href="/#restaurants"
            className="text-gray-600 hover:text-orange-600"
          >
            Restaurants
          </a>

          <a
            href="/#about"
            className="text-gray-600 hover:text-orange-600"
          >
            About
          </a>
        </div>

        <div className="hidden sm:block">
          <span className="text-sm text-gray-500">
            Compare. Save. Enjoy.
          </span>
        </div>

      </div>
    </nav>
  )
}

export default Navbar
