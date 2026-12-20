import Link from 'next/link'

export default function Footer() {
  return (
    <footer className="mt-12 text-center mb-4">
      Powered by{' '}
      <Link href="https://seclab.id" target="_blank">
        <span className="text-red-500">seclab</span>.id
      </Link>
    </footer>
  )
}
