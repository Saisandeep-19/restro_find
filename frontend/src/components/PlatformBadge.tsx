
interface Props {
  platform: string
}

function PlatformBadge({ platform }: Props) {
  const isSwiggy = platform.toLowerCase() === 'swiggy'

  return (
    <div className="flex items-center gap-3">
      <div
        className={`flex h-11 w-11 items-center justify-center rounded-xl text-lg font-extrabold text-white ${
          isSwiggy ? 'bg-orange-500' : 'bg-red-500'
        }`}
      >
        {isSwiggy ? 'S' : 'Z'}
      </div>

      <div>
        <p className="font-bold text-stone-800">{platform}</p>
        <p className="text-xs text-stone-500">Ordering platform</p>
      </div>
    </div>
  )
}

export default PlatformBadge
