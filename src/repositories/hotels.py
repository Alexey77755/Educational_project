from datetime import date

from sqlalchemy import func, select

from src.exceptions import AllHotelsAreBookedException, NoRoomsInDatabaseException
from src.models.hotels import HotelsOrm
from src.models.rooms import RoomsOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import HotelDataMapper
from src.repositories.utils import rooms_ids_for_booking
from src.schemas.hotels import Hotel


class HotelsRepository(BaseRepository):
    model = HotelsOrm
    mapper = HotelDataMapper

    async def get_filtered_by_time(
            self,
            date_from: date,
            date_to: date,
            location,
            title,
            limit,
            offset,
    ) -> list[Hotel]:

        has_any_rooms = await self.session.scalar(select(RoomsOrm.id).limit(1))
        if not has_any_rooms:
            raise NoRoomsInDatabaseException

        rooms_ids_to_get = rooms_ids_for_booking(date_from=date_from, date_to=date_to)
        hotels_ids_to_get = (
            select(RoomsOrm.hotel_id)
            .select_from(RoomsOrm)
            .where(RoomsOrm.id.in_(rooms_ids_to_get))
        )

        query = select(HotelsOrm).where(HotelsOrm.id.in_(hotels_ids_to_get))

        if location:
            query = query.filter(
                func.lower(HotelsOrm.location).contains(location.strip().lower())
            )
        if title:
            query = query.filter(
                func.lower(HotelsOrm.title).contains(title.strip().lower())
            )

        query = query.limit(limit).offset(offset)

        # print(hotels_ids_to_get.compile(bind=engine, compile_kwargs={"literal_binds": True}))
        result = await self.session.execute(query)
        hotels_orm: list[HotelsOrm] = result.scalars().all()
        if not hotels_orm:
            raise AllHotelsAreBookedException

        return [
            HotelDataMapper.map_to_domain_entity(hot) for hot in hotels_orm
        ]
