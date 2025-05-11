int calculate(int a, int b)
{
    int result = a + b;
    return result;
}

int main()
{
    int x = 10;
    int y = 20;
    int sum = calculate(x, y);
    int res = 24234 * 100;
    if (sum > 25)
    {
        printf("Large sum: %d\n", sum);
    }
    else
    {
        printf("Small sum: %d\n", sum);
    }
    return 0;
}

