
interface Props {
  search: string
  setSearch: (value: string) => void
  onSearch: () => void
}

function SearchBar({ search, setSearch, onSearch }: Props) {
  return (
    <div className="flex flex-col sm:flex-row gap-3 max-w-3xl mx-auto">
      <input
        type="text"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') onSearch()
        }}
        placeholder="Search restaurants..."
        className="flex-1 px-5 py-4 rounded-xl border border-gray-300 outline-none focus:ring-2 focus:ring-orange-500"
      />

      <button
        onClick={onSearch}
        className="bg-orange-600 text-white px-8 py-4 rounded-xl hover:bg-orange-700"
      >
        Search
      </button>
    </div>
  )
}

export default SearchBar
