from src.schemas.facilities import Facility, FacilityAdd
from src.services.base import DBService
from src.tasks.tasks import test_task


class FacilitiesService(DBService):

    async def get_All_facilities(self) ->list[Facility]:
        facility:list[Facility] = await self.db.facilities.get_all()
        return facility

    async def create_facility(
            self,
            facilities_date: FacilityAdd,
    ) -> Facility:
        facility:Facility = await self.db.facilities.add(facilities_date)
        await self.db.commit()

        test_task.delay()

        return facility
