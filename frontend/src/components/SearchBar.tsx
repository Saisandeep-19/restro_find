
interface Props {
  search: string
  setSearch: (value: string) => void
  onSearch: () => void
}

function SearchBar({ search, setSearch, onSearch }: Props) {
  return (
    <div className="flex flex-col sm:flex-row gap-3 bg-white p-2 rounded-2xl shadow-lg border border-orange-100">

      <div className="flex flex-1 items-center gap-3 px-4">
        <span className="text-2xl">🔍</span>

        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') onSearch()
          }}
          placeholder="Search restaurants..."
          className="w-full py-4 outline-none text-gray-800 placeholder:text-gray-400 bg-transparent"
        />
      </div>

      <button
        onClick={onSearch}
        className="bg-orange-600 text-white px-9 py-4 rounded-xl font-semibold hover:bg-orange-700 transition shadow-sm"
      >
        Search Restaurants
      </button>

    </div>
  )
}

export default SearchBar
