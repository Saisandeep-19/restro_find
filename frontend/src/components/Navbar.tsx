
function Navbar() {
  return (
    <nav className="w-full bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">

        <h1 className="text-2xl font-bold text-orange-600">
          RestroFind
        </h1>

        <div className="hidden md:flex items-center gap-8 text-gray-600">
          <a href="#" className="hover:text-orange-600">Home</a>
          <a href="#" className="hover:text-orange-600">Restaurants</a>
          <a href="#" className="hover:text-orange-600">Compare Prices</a>
        </div>

        <button className="bg-orange-600 text-white px-5 py-2 rounded-lg hover:bg-orange-700">
          Get Started
        </button>

      </div>
    </nav>
  )
}

export default Navbar
