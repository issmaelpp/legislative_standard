import { useState } from 'react'

export default function PersonPhoto({ image, name, large = false }: {
  image?: string | null
  name: string
  large?: boolean
}) {
  const [failedImage, setFailedImage] = useState<string | null>(null)
  const size = large ? 'h-40 w-40 sm:h-48 sm:w-48' : 'h-14 w-14'

  if (image && image !== failedImage) {
    return (
      <img
        src={image}
        alt={`Foto de ${name}`}
        width={large ? 192 : 56}
        height={large ? 192 : 56}
        loading={large ? 'eager' : 'lazy'}
        decoding="async"
        onError={() => setFailedImage(image)}
        className={`${size} shrink-0 object-contain`}
      />
    )
  }

  return (
    <span
      aria-label={`Sin foto de ${name}`}
      className={`${size} flex shrink-0 items-center justify-center rounded-full bg-gray-100 font-medium text-gray-500 ${large ? 'text-4xl' : 'text-sm'}`}
    >
      {name.split(/\s+/).filter(Boolean).map((part) => part[0]).filter((_, index, parts) => index === 0 || index === parts.length - 1).join('')}
    </span>
  )
}
