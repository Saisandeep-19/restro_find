
interface Props {
  search: string
  setSearch: (value: string) => void
  onSearch: () => void
}

function SearchBar({ search, setSearch, onSearch }: Props) {
  return (
    <div className="flex flex-col gap-2 rounded-2xl border border-orange-100 bg-white p-2 shadow-lg sm:flex-row sm:items-center">

      <div className="flex min-w-0 flex-1 items-center gap-3 px-3">
        <span className="text-xl" aria-hidden="true">
          🔍
        </span>

        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') onSearch()
          }}
          placeholder="Search restaurants or food items..."
          className="min-w-0 w-full bg-transparent py-3 text-base text-gray-800 outline-none placeholder:text-gray-400 sm:py-4"
        />
      </div>

      <button
        onClick={onSearch}
        className="w-full rounded-xl bg-orange-600 px-6 py-3 font-semibold text-white shadow-sm transition hover:bg-orange-700 sm:w-auto sm:px-9 sm:py-4"
      >
        Search
      </button>
    </div>
  )
}

export default SearchBar