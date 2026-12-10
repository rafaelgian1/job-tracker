import datetime as dt

from pydantic import BaseModel, ConfigDict, Field


class CVResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    uploaded_at: dt.datetime
    extracted_skills: list[str] | None   
    '''The list of 
    skills extracted from the CV, if no skills were extracted, 
    this will be an empty list or if no extraction was made, it will be None '''
    