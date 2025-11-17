  在xueqingbiaoshi文件下
	运行 python main.py

如需打包成exe，需
(base) PS G:\xueqingbiaoshi> pyinstaller main.py `     
>>   --name MentorCompetition `
>>   --noconsole `
>>   --paths . `
>>   --hidden-import api `
>>   --hidden-import data_store `
>>   --hidden-import models `
>>   --hidden-import scoring `
>>   --add-data "frontend_dist;frontend_dist" `
>>   --add-data "photos;photos" `
>>   --add-data "mentors.db;."
<img width="641" height="300" alt="image" src="https://github.com/user-attachments/assets/45d34045-cd5f-422a-9a84-cddb6bd1eaa8" />
