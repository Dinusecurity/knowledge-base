'use server'

import prisma from '@db'
import { PrismaClientValidationError } from '@prisma/client/runtime/library'

export async function getAllProjects(where) {
  if (!where) {
    throw new Error('Argument `where`: Value is missing.')
  }

  try {
    const projects = await prisma.project.findMany({
      where: where,
      include: {
        owner: {
          include: {
            teams: {
              include: {
                members: true,
              },
            },
          },
        },
      },
    })
    return projects
  } catch (e) {
    if (e instanceof PrismaClientValidationError) {
      throw new Error('Argument `where`: Invalid value provided. Expected ProjectWhereInput, provided String.')
    }
  }
}

export async function getAllPublicProjects() {
  const projects = await getAllProjects({
    visible: true,
  })
  return projects
}

export async function getProjectById(id) {
  const projects = await getAllProjects({
    id: id,
  })
  return projects[0]
}
