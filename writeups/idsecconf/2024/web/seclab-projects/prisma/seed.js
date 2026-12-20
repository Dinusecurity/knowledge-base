const bcrypt = require('bcrypt')
const { PrismaClient } = require('@prisma/client')

const prisma = new PrismaClient()

async function main() {
  await prisma.project.deleteMany()
  await prisma.team.deleteMany()
  await prisma.user.deleteMany()

  const admin = await prisma.user.upsert({
    where: { username: process.env.ADMIN_USERNAME },
    update: {},
    create: {
      username: process.env.ADMIN_USERNAME,
      password: await bcrypt.hash(process.env.ADMIN_PASSWORD, 2),
      name: process.env.ADMIN_NAME,
      isAdmin: true,
    },
  })

  const bob = await prisma.user.upsert({
    where: { username: 'bob' },
    update: {},
    create: {
      username: 'bob',
      password: await bcrypt.hash('bob', 2),
      name: 'Bob The Manager',
    },
  })

  const charlie = await prisma.user.upsert({
    where: { username: 'charlie' },
    update: {},
    create: {
      username: 'charlie',
      password: await bcrypt.hash('beethoven', 2),
      name: 'Charlie Ross',
      projects: {
        create: [
          {
            title: 'OffSec Official Partner',
            description:
              "Seclab is an official partner of Offensive Security, a renowned organization in the field of cybersecurity training and certification. This partnership allows Seclab to offer specialized training programs and courses that adhere to Offensive Security's high standards, providing participants with hands-on experience in penetration testing, ethical hacking, and other critical cybersecurity skills.",
            visible: true,
          },
          {
            title: 'Seclab.id Campus Hiring',
            description:
              'Seclab collaborates with local universities to conduct campus hiring events, aiming to recruit talented graduates who have specialized skills in cybersecurity, information technology, and computer science. This initiative is designed to identify promising young professionals and offer them opportunities to kickstart their careers with Seclab, providing training, mentorship, and career development paths.',
            visible: true,
          },
          {
            title: 'Human Development',
            description:
              'The Seclab Human Development program is a comprehensive initiative aimed at fostering the personal and professional growth of Seclab employees. It includes a variety of training programs, workshops, and courses focused on enhancing technical skills, leadership abilities, and overall career development to ensure the team remains at the forefront of the cybersecurity industry.',
            visible: true,
          },
          {
            title: 'Seclab.id CTF',
            description:
              'Seclab hosts a Capture The Flag (CTF) competition, a cybersecurity contest where participants solve challenges that simulate real-world scenarios in ethical hacking and digital forensics. This event provides a platform for students, professionals, and enthusiasts to sharpen their skills, showcase their knowledge, and compete against others in a challenging and educational environment.',
            visible: false,
          },
        ],
      },
    },
  })

  const developer = await prisma.team.create({
    data: {
      name: 'Developer Team',
      members: {
        connect: [{ id: bob.id }, { id: charlie.id }],
      },
    },
  })

  const management = await prisma.team.create({
    data: {
      name: 'Management Team',
      members: {
        connect: [{ id: admin.id }, { id: bob.id }],
      },
    },
  })

  console.log({ admin, bob, charlie, developer, management })
}

main()
  .then(async () => {
    await prisma.$disconnect()
  })
  .catch(async (e) => {
    console.error(e)
    await prisma.$disconnect()
    process.exit(1)
  })
